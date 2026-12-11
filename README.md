# [Get Going Fast | RelayVSR for Windows](https://getgoingfast.pro/tools/relayvsr/)

[![A kingfisher resolving from coarse pixels to detailed feathers](assets/relayvsr.jpg)](https://getgoingfast.pro/tools/relayvsr/)

Upscale video to four times its original width and height locally with an NVIDIA GPU. [Get the Windows installer and instructions](https://getgoingfast.pro/tools/relayvsr/).

Extract the whole ZIP, run `installer.bat`, then drag a video onto `run.bat`. The output appears beside the input as a silent H.264 MP4 with the original frame rate. Existing outputs are preserved. First setup downloads about 10.2 GB of model weights plus the Python and CUDA runtime. Tested on Windows with an RTX 4090.

The [upstream RelayVSR project](https://github.com/kopperx/RelayVSR) is by Xijun Wang, Xin Li, Zirui Lang, Suhang Yao, Haoran Li and Zhibo Chen. This distribution packages upstream inference revision `df964c58ebe20279602b82b75944549096aa2225` with a native Windows launcher and verified [model downloads](https://huggingface.co/kopper/RelayVSR). The inference code retains its Apache-2.0 license and upstream notices.
