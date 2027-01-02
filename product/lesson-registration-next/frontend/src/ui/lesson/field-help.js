import { fieldHelp } from '../../core/lesson-requirements.js';
import { el } from '../dom.js';

let sequence = 0;
let active = null;

/** One anchored tooltip, no reflow and no new tab stop. Focus works on touch
 * screens too; Escape dismisses the hint without changing the input value. */
export function attachFieldHelp(element, path, options={}, inputs=[]) {
  const help=fieldHelp(path,options);
  if(!help.description||!help.format)return null;
  const id='lesson-help-'+(++sequence);
  // Keep the three semantic rows and text accessible; make long values scan
  // as separate lines without adding focusable controls or changing layout.
  const split=(kind,value)=>{
    const re=kind==='requirement'?/ \/ (?=(?:필수|조건부|선택):)/g:kind==='format'?/ · (?=(?:공통(?: 권장)?|올리오|크몽|숨고(?: 견적| 프로필)?|프람피(?: 신규 서비스| 대면)?|힙합플레이야):)/g:null;
    if(!re)return [value];
    const parts=value.split(re),sep=kind==='requirement'?' / ':' · ';
    return parts.flatMap((part,i)=>[...(i?[el('span',{class:'help-separator','aria-hidden':'true'},sep)]:[]),el('span',{class:'help-value-line'},part)]);
  };
  const row=(kind,label,value,cls='')=>el('p',{'data-help-kind':kind,class:'field-help-row'},el('strong',{},label+': '),el('span',{class:cls},...split(kind,value)));
  const tooltip=el('div',{class:'lesson-field-help',id,role:'tooltip',hidden:true},
    row('description','입력 내용',help.description),row('requirement','플랫폼',help.requirement,'platform-requirement'),row('format','형식',help.format,'field-format'));
  element.dataset.fieldHelp='';element.append(tooltip);
  for(const input of inputs) input.setAttribute('aria-describedby',[input.getAttribute('aria-describedby'),id].filter(Boolean).join(' '));
  const hide=()=>{
    tooltip.hidden=true;
    if(active===hide){active=null;document.removeEventListener('keydown',escape);window.removeEventListener('scroll',position,true);window.removeEventListener('resize',position);}
  };
  const escape=e=>{if(e.key==='Escape')hide();};
  const position=()=>{
    if(!element.isConnected){hide();return;}
    const r=element.getBoundingClientRect(),t=tooltip.getBoundingClientRect(),gap=4;
    if(r.bottom<=0||r.top>=window.innerHeight){hide();return;}
    const left=Math.max(8,Math.min(r.left,window.innerWidth-t.width-8));
    const above=r.top-t.height-gap;
    const top=above>=8?above:Math.max(8,Math.min(r.bottom+gap,window.innerHeight-t.height-8));
    tooltip.style.left=left+'px';tooltip.style.top=top+'px';
  };
  const show=()=>{
    if(!element.isConnected)return;
    if(active!==hide){active?.();active=hide;document.addEventListener('keydown',escape);window.addEventListener('scroll',position,true);window.addEventListener('resize',position);}
    tooltip.hidden=false;position();
  };
  element.addEventListener('pointerenter',show);
  element.addEventListener('pointerleave',()=>{if(!element.contains(document.activeElement))hide();});
  element.addEventListener('focusin',e=>{if(e.target.closest('[data-field-help]')===element)show();});
  element.addEventListener('focusout',e=>{if(!element.contains(e.relatedTarget))hide();});
  return id;
}
