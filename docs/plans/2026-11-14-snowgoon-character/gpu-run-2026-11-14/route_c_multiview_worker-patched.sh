#!/usr/bin/env bash
set -euo pipefail
cd ~/spike
BASE=pytorch/pytorch@sha256:a55ff10111eb11f998884327d37361592e632899edd24fce99886b69289e33e6
sudo docker pull "$BASE"
sudo docker image inspect --format '{{index .RepoDigests 0}}' "$BASE" > out/base-image-digest.txt
sudo docker run -d --name trellis --gpus all --shm-size=8g \
  -e DEBIAN_FRONTEND=noninteractive -e TORCH_CUDA_ARCH_LIST=8.9 -e MAX_JOBS=3 \
  -e ATTN_BACKEND=xformers -e SPCONV_ALGO=native \
  -v "$PWD/in:/in:ro" -v "$PWD/out:/out" -v "$PWD/route_c_multiview.py:/driver.py:ro" \
  "$BASE" sleep infinity
sudo docker exec trellis bash -euc '
sed -i "s|http://archive.ubuntu.com|http://us-central1.gce.archive.ubuntu.com|g; s|http://security.ubuntu.com|http://us-central1.gce.archive.ubuntu.com|g" /etc/apt/sources.list
apt-get update -qq
apt-get install -y -qq git libgl1 libegl1 libusb-1.0-0 libglib2.0-0 build-essential
git clone --recursive https://github.com/microsoft/TRELLIS /opt/TRELLIS
cd /opt/TRELLIS
git checkout 193e0502b5cb3eb5997ec457d5340e95d09b158e
git submodule update --init --recursive
git rev-parse HEAD > /out/code-revision.txt
cp LICENSE /out/TRELLIS-LICENSE
printf "%s\n" numpy==1.26.4 open3d==0.18.0 pandas==2.2.3 > /tmp/trellis-constraints.txt
export PIP_CONSTRAINT=/tmp/trellis-constraints.txt
pip install numpy==1.26.4 pillow imageio imageio-ffmpeg tqdm easydict scipy ninja rembg==2.0.59 onnxruntime trimesh huggingface-hub==0.27.1 transformers==4.46.3 opencv-python-headless==4.10.0.84 plyfile open3d==0.18.0
pip install xformers==0.0.27.post2 --index-url https://download.pytorch.org/whl/cu121
pip install spconv-cu120
pip install kaolin==0.17.0 -f https://nvidia-kaolin.s3.us-east-2.amazonaws.com/torch-2.4.0_cu121.html
pip install git+https://github.com/EasternJournalist/utils3d.git@9a4eb15e4021b67b12c460c7057d642626897ec8
pip freeze > /out/pip-freeze.txt
python -c "from huggingface_hub import snapshot_download; snapshot_download(\"microsoft/TRELLIS-image-large\", revision=\"25e0d31ffbebe4b5a97464dd851910efc3002d96\", local_dir=\"/weights\")"
export PYTHONPATH=/opt/TRELLIS
python /driver.py /in/manifest.json /out/candidates /weights
'
