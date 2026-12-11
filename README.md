# [Get Going Fast | RelayVSR for Windows](https://getgoingfast.pro/tools/relayvsr/)

[![A kingfisher resolving from coarse pixels to detailed feathers](assets/relayvsr.jpg)](https://getgoingfast.pro/tools/relayvsr/)

Upscale video to four times its original width and height locally with an NVIDIA GPU. [Get the Windows installer and instructions](https://getgoingfast.pro/tools/relayvsr/).

Extract all files from the ZIP, run installer.bat once, then open run.bat. For an existing installation, extract the new ZIP into the same folder and run update.bat. Open Settings and click Install / verify models (10.2 GB). Then open Upscale video, choose a clip, and click Upscale video. Once models are installed, you can also drag a video onto run.bat. The silent 4× MP4 is saved beside the source at its original frame rate.

The [upstream RelayVSR project](https://github.com/kopperx/RelayVSR) is by Xijun Wang, Xin Li, Zirui Lang, Suhang Yao, Haoran Li and Zhibo Chen. This distribution packages upstream inference revision `df964c58ebe20279602b82b75944549096aa2225` with a native Windows launcher and verified [model downloads](https://huggingface.co/kopper/RelayVSR). The inference code retains its Apache-2.0 license and upstream notices.
