import { Config } from '@remotion/cli/config';

Config.setEntryPoint('src/index.ts');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setConcurrency(4);
Config.setCodec('h264');
Config.setAudioCodec('aac');
Config.setAudioBitrate('256k');
Config.setPixelFormat('yuv420p');
