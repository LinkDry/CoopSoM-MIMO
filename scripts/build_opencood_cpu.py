import os
from pathlib import Path

import numpy
from Cython.Build import cythonize
from setuptools import Extension, setup


if __name__ == "__main__":
    base = Path(os.environ["COOPSOM_ASSETS"]).resolve()
    build = base / "build_ext"
    extension = Extension(
        "opencood.utils.box_overlaps",
        [str(base / "OpenCOOD/opencood/utils/box_overlaps.pyx")],
        include_dirs=[numpy.get_include()],
    )
    setup(
        name="opencood-local-cpu-extension",
        ext_modules=cythonize([extension], build_dir=str(build / "cython"),
                              compiler_directives={"language_level": 3}),
        script_args=["build_ext", "--build-lib", str(build / "lib"),
                     "--build-temp", str(build / "obj")],
    )
