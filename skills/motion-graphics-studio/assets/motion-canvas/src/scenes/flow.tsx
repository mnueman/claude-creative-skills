import {makeScene2D, Rect, Txt, Line} from '@motion-canvas/2d';
import {all, createRef, sequence, waitFor, easeOutCubic} from '@motion-canvas/core';
export default makeScene2D(function* (view) {
  const boxes = ['Request', 'Cache', 'Database'].map((label, i) => {
    const r = createRef<Rect>();
    view.add(<Rect ref={r} x={(i - 1) * 300} width={200} height={90} radius={14} fill={'#1C2A4A'} opacity={0} scale={0.8}><Txt text={label} fill={'#EAF0FF'} fontFamily={'sans-serif'} fontSize={30} /></Rect>);
    return r;
  });
  const arrows = [0, 1].map(i => {
    const l = createRef<Line>();
    view.add(<Line ref={l} points={[[(i - 1) * 300 + 108, 0], [i * 300 - 108, 0]]} stroke={'#FF7A59'} lineWidth={5} endArrow arrowSize={14} end={0} />);
    return l;
  });
  yield* sequence(0.15, ...boxes.map(b => all(b().opacity(1, 0.4), b().scale(1, 0.4, easeOutCubic))));
  yield* arrows[0]().end(1, 0.4);
  yield* arrows[1]().end(1, 0.4);
  yield* waitFor(1);
});
