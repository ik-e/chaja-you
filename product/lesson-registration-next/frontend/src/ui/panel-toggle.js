import { el, svg } from './dom.js';

/** A fixed-position layout control: the shaded portion is the displayed panel. */
export function panelToggle(side, onClick) {
  const zones = {left:{x:3,y:4,width:6,height:16,line:'M9 4v16'},right:{x:15,y:4,width:6,height:16,line:'M15 4v16'}};
  const {line,...zone}=zones[side];
  const fill=svg('rect',{...zone,rx:1,class:'panel-toggle__fill'});
  const icon=svg('svg',{viewBox:'0 0 24 24',width:22,height:22,fill:'none',stroke:'currentColor','stroke-width':'1.6','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'},
    fill,svg('rect',{x:3,y:4,width:18,height:16,rx:2}),svg('path',{d:line}));
  return el('button',{type:'button',class:`app-panel-toggle app-panel-toggle--${side}`,on:{click:onClick}},icon);
}

export function updatePanelToggle(button, title, expanded) {
  const label=title+(expanded?' 접기':' 펼치기');
  button.setAttribute('title',label);
  button.setAttribute('aria-label',label);
  button.setAttribute('aria-expanded',String(expanded));
}
