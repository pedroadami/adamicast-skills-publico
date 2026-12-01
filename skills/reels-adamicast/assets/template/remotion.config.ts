// Vale para o CLI (studio/still/render). A API Node nao le este arquivo.
import {Config} from '@remotion/cli/config';

Config.setRspack(true);
Config.setVideoImageFormat('jpeg');
Config.setColorSpace('bt709');
Config.setChromiumOpenGlRenderer('angle'); // RTX 3060 via ANGLE
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);
