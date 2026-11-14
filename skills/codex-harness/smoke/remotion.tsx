import React from 'react';
import {AbsoluteFill, Composition, interpolate, registerRoot, useCurrentFrame} from 'remotion';

const Motion = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#101b29', color: '#f3f5ef', fontFamily: 'sans-serif', justifyContent: 'center', paddingLeft: 60}}>
      <div style={{fontSize: 18, color: '#7ce6cf', letterSpacing: 3}}>REMOTION / LOCAL RENDER</div>
      <div style={{fontSize: 48, marginTop: 20}}>One frame at a time.</div>
      <div style={{position: 'absolute', bottom: 56, left: 60, width: 520, height: 4, backgroundColor: '#7ce6cf', scale: `${interpolate(frame, [0, 59], [0, 1])} 1`, transformOrigin: 'left'}} />
      <div style={{position: 'absolute', right: 70, top: 50, width: 20, height: 20, borderRadius: 10, backgroundColor: '#ffa16b', translate: `0px ${interpolate(frame, [0, 59], [0, 200])}px`}} />
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Smoke" component={Motion} durationInFrames={60} fps={30} width={640} height={360} />);
