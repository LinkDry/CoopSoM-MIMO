import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from time import perf_counter
import sys
import zipfile

import numpy as np
import torch

BASE = Path(os.environ.get("COOPSOM_ASSETS", Path(__file__).resolve().parent)).resolve()
sys.path.insert(0, str(BASE / "OpenCOOD"))
os.environ["MPLBACKEND"] = "Agg"
CUDA_DLLS = os.add_dll_directory(str(Path(torch.__file__).resolve().parent / "lib")) if os.name == "nt" else None
import opencood.utils
opencood.utils.__path__.append(str(BASE / "build_ext" / "lib" / "opencood" / "utils"))

from opencood.data_utils.datasets import build_dataset
from opencood.data_utils.datasets.basedataset import BaseDataset
from opencood.hypes_yaml.yaml_utils import load_yaml
from opencood.models.point_pillar_intermediate import PointPillarIntermediate
from opencood.utils.eval_utils import calculate_ap, caluclate_tp_fp
from opencood.utils.transformation_utils import x1_to_x2
from opencood.utils import box_utils
from scipy.spatial.transform import Rotation

# The upstream parser splits paths on '/', which is not valid for native Windows paths.
BaseDataset.extract_timestamps = staticmethod(lambda names: [Path(name).stem for name in names])


def ego_only(data):
    voxels = data["processed_lidar"]
    indices = voxels["voxel_coords"][:, 0] == 0
    assert int(data["record_len"][0]) == 2 and bool(indices.any()) and not bool(indices.all())
    return {**data, "processed_lidar": {k: v[indices] for k, v in voxels.items()},
            "record_len": torch.ones_like(data["record_len"])}


def init_model(root):
    archive = BASE / "assets" / "pointpillar_attentive_fusion.zip"
    path = "pointpillar_attentive_fusion/pointpillar_attentive_fusion/"
    targets = BASE / "assets" / "opv2v-attentive-uncompressed"
    targets.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        for filename in ("config.yaml", "latest.pth"):
            (targets / filename).write_bytes(bundle.read(path + filename))
    config = load_yaml(targets / "config.yaml")
    config["validate_dir"] = str(root)
    config["train_params"] = {**config.get("train_params", {}), "max_cav": 2}
    model = PointPillarIntermediate(config["model"]["args"])
    weights_path = targets / "latest.pth"
    state = torch.load(weights_path, map_location="cpu", weights_only=True)
    model.load_state_dict(state, strict=True)
    model.requires_grad_(False).eval().cuda()
    with weights_path.open("rb") as f:
        sha256 = hashlib.file_digest(f,"sha256").hexdigest()
    assert config["model"]["args"]["base_bev_backbone"]["compression"] == 0
    print("Strict checkpoint loaded:", sha256, flush=True)
    return config, model, sha256


def transform_reference(pose):
    x_coord,y_coord,z_coord,roll,yaw,pitch = pose
    rot = Rotation.from_euler("ZYX", [yaw,-pitch,-roll], degrees=True).as_matrix()
    matrix = np.eye(4)
    matrix[:3,:3], matrix[:3,3] = rot, [x_coord,y_coord,z_coord]
    return matrix


def transform_points(transform, xyz):
    return xyz @ transform[:3,:3].T + transform[:3,3]


def geometry(dataset, idx, frame, output, make_plot):
    cavs = dataset.retrieve_base_data(idx, cur_ego_pose_flag=True)
    assert len(cavs) == 2 and list(cavs) == [frame["ego"],frame["teammate"]]
    primary,other = list(cavs.values())
    assert primary["ego"] and not other["ego"] and primary["time_delay"] == other["time_delay"] == 0
    ego,remote = primary["params"],other["params"]
    e = transform_reference(ego["lidar_pose"])
    t = transform_reference(remote["lidar_pose"])
    direction = np.linalg.solve(e,t)
    upstream = remote["transformation_matrix"]
    errors = dict(matrix_max=float(np.max(np.abs(upstream-direction))),
                  inverse_max=float(np.max(np.abs(x1_to_x2(ego["lidar_pose"], remote["lidar_pose"]) @ upstream - np.eye(4)))),
                  ortho_max=float(np.max(np.abs(upstream[:3,:3].T @ upstream[:3,:3]-np.eye(3)))),
                  teammate_distance_m=float(np.linalg.norm(direction[:2,3])),
                  teammate_yaw_deg=float(np.degrees(np.arctan2(direction[1,0],direction[0,0]))))
    assert max(errors[k] for k in ("matrix_max","inverse_max","ortho_max")) < 1e-7
    common = set(ego["vehicles"]) & set(remote["vehicles"])
    errors["common_labels"] = len(common)
    center_diff, yaw_diff = [], []
    for key in sorted(common):
        observed = []
        for labels, world in [(ego["vehicles"], e), (remote["vehicles"], t)]:
            item = labels[key]
            center = np.add(item["location"], item["center"])
            object_pose = transform_reference([*center,*item["angle"]])
            loc_pose = np.linalg.solve(world,object_pose)
            observed.append(loc_pose if world is e else direction @ loc_pose)
        center_diff.append(np.linalg.norm(observed[0][:3,3]-observed[1][:3,3]))
        yaw_diff.append(abs(np.degrees(np.arctan2(
            np.linalg.det(np.stack((observed[0][:2,0],observed[1][:2,0]))),
            np.dot(observed[0][:2,0],observed[1][:2,0])))))
    errors["common_center_max_m"] = float(max(center_diff)) if center_diff else None
    errors["common_yaw_max_deg"] = float(max(yaw_diff)) if yaw_diff else None
    if make_plot:
        from matplotlib import pyplot as plt
        fig,ax = plt.subplots(figsize=(10,5),layout="constrained")
        plot_range = np.array(dataset.params['preprocess']['cav_lidar_range'])
        for label,source,tf,color in [("Ego",primary,np.eye(4),"#2477a5"),("Teammate → ego",other,direction,"#d67131")]:
            points = transform_points(tf,source["lidar_np"][::8,:3])
            nearby = (points[:,2]>-2.9)&(points[:,2]<1)
            ax.scatter(*points[nearby,:2].T,s=1,alpha=.35,color=color,label=label)
            ax.quiver(*tf[:2,3], *tf[:2,0]*4, angles="xy",scale_units="xy",scale=1,color=color,width=.005)
        boxes = {}
        for meta in (remote,ego):
            box_utils.project_world_objects(meta["vehicles"],boxes,ego["lidar_pose"],plot_range,"hwl")
        if boxes:
            bbox = np.concatenate(list(boxes.values()))
            for box,corner in zip(bbox,box_utils.boxes_to_corners_3d(bbox,"hwl")):
                ax.plot(*corner[[0,1,2,3,0],:2].T,color="#25382f",lw=.75)
                ax.quiver(*box[:2],np.cos(box[-1])*2,np.sin(box[-1])*2,angles="xy",scale_units="xy",scale=1,color="#25382f",width=.002)
        ax.set(xlim=(max(plot_range[0], -75),min(plot_range[3],75)),ylim=(plot_range[1],plot_range[4]),
               xlabel="Ego x (m)",ylabel="Ego y (m)",title=f'{frame["scene"]} | {frame["frame"]} | ego {frame["ego"]} / teammate {frame["teammate"]}')
        ax.set_aspect("equal"); ax.legend(loc="upper left",markerscale=4)
        fig.savefig(output / f'alignment-{frame["scene"]}-{frame["frame"]}.png',dpi=120)
        plt.close(fig)
    return errors


def ap_stats():
    return {iou: {"tp":[],"fp":[],"score":[],"gt":0} for iou in (.5,.7)}


def run(model, dataset, data, mode):
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    begin = perf_counter()
    frames = {key: value.cuda() for key,value in data["processed_lidar"].items()}
    gpu = {**data, "processed_lidar": frames, "record_len": data["record_len"].cuda(), "anchor_box": data["anchor_box"].cuda(),
           "transformation_matrix": data["transformation_matrix"].cuda()}
    torch.cuda.synchronize()
    forward = perf_counter()
    result = model(gpu)
    torch.cuda.synchronize()
    forward_ms = 1000 * (perf_counter()-forward)
    pred, scores = dataset.post_processor.post_process({"ego":gpu},{"ego":result})
    torch.cuda.synchronize()
    pred, scores = (None,None) if pred is None else (pred.cpu(),scores.cpu())
    return pred, scores, dict(mode=mode,forward_ms=forward_ms,transfer_forward_nms_ms=1000*(perf_counter()-begin),
                             peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
                             peak_reserved_mib=torch.cuda.max_memory_reserved()/2**20)


def write_csv(path, rows):
    with path.open("w",newline="",encoding="utf-8") as out:
        writer = csv.DictWriter(out,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--data",type=Path,required=True)
    args.add_argument("--manifest",type=Path,required=True)
    args.add_argument("--out",type=Path,required=True)
    args.add_argument("--smoke", action="store_true")
    opts = args.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    assert torch.cuda.is_available() and torch.cuda.get_device_capability() == (12,0)
    assert torch.version.cuda == "12.8", torch.version.cuda
    torch.manual_seed(20261208)
    torch.backends.cudnn.benchmark = False
    config,model,weight_sha = init_model(opts.data)
    dataset = build_dataset(config,visualize=False,train=False)
    manifest = json.loads(opts.manifest.read_text())
    assert len(dataset) == len(manifest)
    assert dataset.proj_first and not dataset.loc_err_flag and not dataset.async_flag
    first_frames = {}
    for idx,frame in enumerate(manifest): first_frames.setdefault(frame["scene"],idx)
    warmed = False
    rows,measurements,alignment,omitted = [],[],[],[]
    modes = {name:ap_stats() for name in ("A0","A1")}
    scene_modes = {name:{mode:ap_stats() for mode in modes} for name in first_frames}
    with torch.inference_mode():
        for idx,frame in enumerate(manifest):
            np.random.seed(20261208+idx)
            start = perf_counter()
            sampled = dataset[idx]
            row = dataset.collate_batch_test([sampled])["ego"]
            prep_ms = (perf_counter()-start)*1000
            if tuple(row["record_len"].tolist()) != (2,):
                omitted.append({**frame,"reason":"fewer than two agents under upstream range filter"})
                continue
            if frame["scene"] not in {entry["scene"] for entry in alignment} and len(alignment) < 20:
                alignment.append({**frame,**geometry(dataset,idx,frame,opts.out,True)})
            solo = ego_only(row)
            if not warmed:
                for _ in range(5):
                    for name,data in [("A0",solo),("A1",row)]: run(model,dataset,data,name)
                warmed = True
            gt = dataset.post_processor.generate_gt_bbx({"ego":row}).cpu()
            branches = [("A0",solo),("A1",row)]
            if idx % 2: branches.reverse()
            for name,data in branches:
                pred,score,metrics = run(model,dataset,data,name)
                measurements.append({**frame,"joint_cpu_preprocess_ms":prep_ms,**metrics})
                for iou in (.5,.7):
                    caluclate_tp_fp(pred,score,gt,modes[name],iou)
                    caluclate_tp_fp(pred,score,gt,scene_modes[frame["scene"]][name],iou)
            rows.append({**frame,"num_gt":len(gt)})
            if opts.smoke or len(rows)%8 == 0: print("scored",len(rows),frame,flush=True)
            if opts.smoke: break
    def summarize(stat):
        return {str(iou): {"ap":calculate_ap(stat,iou,True)[0],"gt":stat[iou]["gt"],
                           "tp":sum(stat[iou]["tp"]),"fp":sum(stat[iou]["fp"])} for iou in (.5,.7)}
    assert len(rows) > 0 and len(measurements) == 2*len(rows)
    timings = {}
    for name in modes:
        selected = [r for r in measurements if r["mode"]==name]
        timings[name] = {k:{"p50":float(np.median(values)),"p95":float(np.percentile(values,95)),"max":float(max(values))}
                         for k in selected[0] if k.endswith(("_ms","_mib"))
                         for values in [[r[k] for r in selected]]}
    result = {"gpu":torch.cuda.get_device_name(),"arch":torch.cuda.get_device_capability(),"torch":torch.__version__,
              "cuda":torch.version.cuda,"weight_sha256":weight_sha,"frames":len(rows),"scenes":len(set(x["scene"] for x in rows)),
              "geometry_frames":len(alignment),"omitted":omitted,"timings":timings,"ap":{name:summarize(stat) for name,stat in modes.items()},
              "scene_ap":{scene:{name:summarize(stat) for name,stat in all_modes.items()} for scene,all_modes in scene_modes.items() if all_modes["A0"][.7]["gt"]}}
    write_csv(opts.out/"frames.csv",rows); write_csv(opts.out/"timings.csv",measurements); write_csv(opts.out/"geometry.csv",alignment)
    (opts.out/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("scene_ap","omitted")},indent=2),flush=True)


if __name__ == "__main__":
    main()
