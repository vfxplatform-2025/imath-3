# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess

def run_cmd(cmd, cwd=None):
    print(f"[RUN] {cmd}")
    subprocess.run(cmd, shell=True, cwd=cwd, check=True)

def clean_build_dir(path):
    """build 디렉토리 내부만 삭제하되, *.rxt 및 variant.json 파일은 보존"""
    if os.path.isdir(path):
        print(f"🧹 Cleaning build dir (preserve *.rxt, variant.json): {path}")
        for item in os.listdir(path):
            if item.endswith(".rxt") or item == "variant.json":
                continue
            p = os.path.join(path, item)
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                os.remove(p)
    else:
        os.makedirs(path, exist_ok=True)

def clean_install_dir(path):
    """install 디렉토리는 전부 삭제"""
    if os.path.isdir(path):
        print(f"🧹 Removing install dir: {path}")
        shutil.rmtree(path, ignore_errors=True)

def copy_license(src_dir, install_root):
    for fname in ("LICENSE", "LICENSE.md", "COPYING", "COPYRIGHT"):
        p = os.path.join(src_dir, fname)
        if os.path.isfile(p):
            dst = os.path.join(install_root, "LICENSE")
            print(f"📄 Copying {fname} → {dst}")
            shutil.copy(p, dst)
            break

def copy_package_py(source_path, install_root):
    src = os.path.join(source_path, "package.py")
    dst = os.path.join(install_root, "package.py")
    if os.path.isfile(src):
        print(f"📄 Copying package.py → {dst}")
        shutil.copy(src, dst)

def write_build_marker(build_root):
    marker = os.path.join(build_root, "build.rxt")
    print(f"📝 Touching build marker: {marker}")
    open(marker, "a").close()

def build(source_path, build_path, install_path, targets):
    version = os.environ.get("REZ_BUILD_PROJECT_VERSION", "3.2.0")

    # 1) 소스 디렉토리 확인
    src_dir = os.path.join(source_path, "source", f"Imath-{version}")
    if not os.path.isdir(src_dir):
        raise FileNotFoundError(f"❌ 소스 디렉토리가 없습니다: {src_dir}")
    print(f"✅ Source directory: {src_dir}")

    # 2) build 디렉터리 준비
    clean_build_dir(build_path)

    # 3) install override (variant 경로 포함)
    if "install" in targets:
        variant_subpath = os.environ.get("REZ_BUILD_VARIANT_SUBPATH", "")
        install_root = f"/core/Linux/APPZ/packages/imath/{version}/{variant_subpath}"
        clean_install_dir(install_root)
        # 홈 packages 디렉토리도 삭제
        home_install = os.path.expanduser(f"~/packages/imath/{version}/{variant_subpath}")
        clean_install_dir(home_install)
    else:
        variant_subpath = ""
        install_root = install_path

    # 4) Python 버전 확인
    py_major = os.environ.get("REZ_PYTHON_MAJOR_VERSION", "3")
    py_minor = os.environ.get("REZ_PYTHON_MINOR_VERSION", "13")
    py_version = f"{py_major}.{py_minor}"
    print(f"🐍 Building for Python {py_version}")

    # 5) CMake 빌드 디렉토리 생성
    cmake_build = os.path.join(build_path, "cmake_build")
    os.makedirs(cmake_build, exist_ok=True)

    # 6) 의존성 경로
    boost_root = os.environ.get("REZ_BOOST_ROOT", "")
    pybind11_root = os.environ.get("REZ_PYBIND11_ROOT", "")
    python_root = os.environ.get("REZ_PYTHON_ROOT", "")

    # 7) numpy PYTHONPATH 설정 (CMake가 numpy.get_include()를 실행하기 위해 필요)
    numpy_root = os.environ.get("REZ_NUMPY_ROOT", "")
    if numpy_root:
        numpy_site = os.path.join(numpy_root, f"lib/python{py_version}/site-packages")
        if os.path.isdir(numpy_site):
            current_pythonpath = os.environ.get("PYTHONPATH", "")
            os.environ["PYTHONPATH"] = f"{numpy_site}:{current_pythonpath}" if current_pythonpath else numpy_site
            print(f"📦 NumPy PYTHONPATH added: {numpy_site}")
        else:
            print(f"⚠️ NumPy site-packages not found: {numpy_site}")

    # 8) CMake 구성
    cmake_cmd = (
        f"cmake {src_dir} "
        f"-DCMAKE_INSTALL_PREFIX={install_root} "
        f"-DCMAKE_BUILD_TYPE=Release "
        f"-DPYTHON=ON "
        f"-DBUILD_TESTING=OFF "
        f"-DCMAKE_INSTALL_LIBDIR=lib64 "
    )

    if boost_root:
        cmake_cmd += f"-DBOOST_ROOT={boost_root} "
    if pybind11_root:
        cmake_cmd += f"-Dpybind11_DIR={pybind11_root}/share/cmake/pybind11 "
    if python_root:
        cmake_cmd += f"-DPython3_ROOT_DIR={python_root} "
        python_exe = os.path.join(python_root, "bin", f"python{py_version}")
        if not os.path.exists(python_exe):
            python_exe = os.path.join(python_root, "bin", "python3")
        cmake_cmd += f"-DPython3_EXECUTABLE={python_exe} "
        cmake_cmd += "-DPython3_FIND_STRATEGY=LOCATION "
        print(f"🐍 CMake Python executable: {python_exe}")

    run_cmd(cmake_cmd, cwd=cmake_build)

    # 8) 빌드
    run_cmd("cmake --build . --parallel", cwd=cmake_build)

    # 9) 설치
    if "install" in targets:
        run_cmd("cmake --install .", cwd=cmake_build)

        # package.py를 버전 루트에 복사 (variant 폴더가 아닌 상위 폴더)
        server_base = f"/core/Linux/APPZ/packages/imath/{version}"
        os.makedirs(server_base, exist_ok=True)
        copy_package_py(source_path, server_base)

        copy_license(src_dir, install_root)
        write_build_marker(build_path)

    print(f"✅ imath-{version} (Python {py_version}) build & install completed: {install_root}")

if __name__ == "__main__":
    build(
        source_path  = os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path   = os.environ["REZ_BUILD_PATH"],
        install_path = os.environ["REZ_BUILD_INSTALL_PATH"],
        targets      = sys.argv[1:]
    )
