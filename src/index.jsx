import {registerRoot, Composition} from 'remotion';
import {Reel, calcFrames} from './Reel';
import data from '../data/reel.json';
const FPS=30;
const Root=()=> <Composition id="Reel" component={Reel} fps={FPS} width={1080} height={1920}
  durationInFrames={calcFrames(data,FPS)} defaultProps={{data}}/>;
registerRoot(Root);
