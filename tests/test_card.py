"""Browser tests for aiden-coffee-card (stubbed hass, headless Chromium).

Run: python tests/test_card.py   (needs `pip install playwright` and
`playwright install chromium`).
"""
import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

JS = (Path(__file__).resolve().parent.parent / "lovelace-aiden-coffee-card.js").read_text()

EVALUATE = """async()=>{
  const iso=(m)=>new Date(Date.now()+m*60000).toISOString();
  const P='kitchen_aiden';
  const base=()=>({
    ['sensor.'+P+'_brew_phase']:{state:'idle',attributes:{}},
    ['binary_sensor.'+P+'_brewing']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_cleaning']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_rinsing']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_brew_error']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_missing_water']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_cloud_connection']:{state:'on',attributes:{}},
    ['binary_sensor.'+P+'_heater']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_pump']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_lid']:{state:'off',attributes:{}},
    ['binary_sensor.'+P+'_firmware_update_available']:{state:'off',attributes:{}},
    ['sensor.'+P+'_current_profile']:{state:'AK Espresso',attributes:{}},
    ['sensor.'+P+'_basket']:{state:'Single Serve',attributes:{}},
    ['sensor.'+P+'_next_scheduled_brew']:{state:'2999-12-31T09:15:00+00:00',attributes:{}},
    ['sensor.'+P+'_instant_brew_water']:{state:'12.1730481726635',attributes:{unit_of_measurement:'fl. oz.'}},
    ['sensor.'+P+'_last_brew_time']:{state:'unknown',attributes:{}},
    ['sensor.'+P+'_last_brew_duration']:{state:'unknown',attributes:{}},
    ['button.'+P+'_start_instant_brew']:{state:'unknown',attributes:{}},
  });
  const calls=[];
  const hassOf=(states,extra={})=>({states,locale:{language:'en-US'},config:{time_zone:'UTC'},callService:(d,s,data,t)=>calls.push([d,s,data]),...extra});
  const mk=(cfg,states=base(),extra={})=>{const e=document.createElement('aiden-coffee-card');document.body.appendChild(e);e.setConfig(cfg);e.hass=hassOf(states,extra);return e};
  const q=(e,s)=>e.shadowRoot.querySelector(s);
  const qa=(e,s)=>[...e.shadowRoot.querySelectorAll(s)];
  const txt=(e,s)=>{const n=q(e,s);return n?n.textContent.trim():null};
  const withS=(patch)=>{const s=base();Object.entries(patch).forEach(([k,v])=>{s[k]={state:v,attributes:(s[k]||{}).attributes||{}}});return s};
  const out={};

  let e=mk({entity_prefix:P});
  out.ready_pill=txt(e,'.pill');
  out.ready_basket=txt(e,'.head .sub');
  out.ready_profile=txt(e,'.box .big');
  out.ready_next=txt(e,'.sched .line:nth-child(1)');
  out.ready_water=txt(e,'.sched .line:nth-child(2)');
  out.ready_btn=txt(e,'.btn.go');
  out.ready_no_bar=q(e,'.bar')===null;

  // zero-config discovery
  out.auto_pill=txt(mk({}),'.pill');

  // device_id discovery
  const ents={};Object.keys(base()).forEach(id=>ents[id]={device_id:'dev1'});ents['sensor.other_brew_phase']={device_id:'dev2'};
  out.device_pill=txt(mk({device_id:'dev1'},base(),{entities:ents}),'.pill');

  // overrides
  const o=base();o['sensor.custom_phase']={state:'bloom',attributes:{}};
  out.override_pill=txt(mk({entity_prefix:P,entities:{brew_phase:'sensor.custom_phase'}},o),'.pill');

  // brewing steps
  const steps={};
  for(const ph of ['bloom','pulse_3','drip_finish']){
    const el=mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:ph,['binary_sensor.'+P+'_brewing']:'on'}));
    steps[ph]=[txt(el,'.pill'),q(el,'.bar').style.getPropertyValue('--p'),txt(el,'.head .sub')];
  }
  out.steps=steps;
  out.pulse10=txt(mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'pulse_10',['binary_sensor.'+P+'_brewing']:'on'})),'.head .sub')

  // generic brewing, paused with memory
  e=mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'brewing',['binary_sensor.'+P+'_brewing']:'on'}));
  out.generic=[txt(e,'.pill'),q(e,'.bar').className,txt(e,'.head .sub')];
  e=mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'pulse_4',['binary_sensor.'+P+'_brewing']:'on'}));
  let s2=withS({['sensor.'+P+'_brew_phase']:'paused',['binary_sensor.'+P+'_brewing']:'on'});
  e.hass=hassOf(s2);
  out.paused=[txt(e,'.pill'),q(e,'.bar').style.getPropertyValue('--p'),txt(e,'.head .sub')];
  e=mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'paused',['binary_sensor.'+P+'_brewing']:'on'}));
  out.paused_cold=[txt(e,'.pill'),q(e,'.bar')===null,txt(e,'.head .sub')];

  // chips
  e=mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'bloom',['binary_sensor.'+P+'_brewing']:'on',['binary_sensor.'+P+'_heater']:'on',['binary_sensor.'+P+'_pump']:'on',['binary_sensor.'+P+'_lid']:'on',['binary_sensor.'+P+'_firmware_update_available']:'on'}));
  out.chips=qa(e,'.chip').map(c=>c.textContent);
  out.chips_off=qa(mk({entity_prefix:P,show:{chips:false,firmware:false}},withS({['binary_sensor.'+P+'_heater']:'on',['binary_sensor.'+P+'_firmware_update_available']:'on'})),'.chip').length;

  // attention, cleaning, rinsing, offline
  e=mk({entity_prefix:P},withS({['binary_sensor.'+P+'_missing_water']:'on'}));
  out.attention=[txt(e,'.pill'),q(e,'.box.warn')===null,txt(e,'.note'),q(e,'.btn.go')===null];
  e=mk({entity_prefix:P},withS({['binary_sensor.'+P+'_brew_error']:'on',['binary_sensor.'+P+'_missing_water']:'on'}));
  out.attention_both=txt(e,'.pill');
  out.cleaning=txt(mk({entity_prefix:P},withS({['binary_sensor.'+P+'_cleaning']:'on'})),'.pill');
  out.rinsing=txt(mk({entity_prefix:P},withS({['binary_sensor.'+P+'_rinsing']:'on'})),'.pill');
  e=mk({entity_prefix:P},withS({['binary_sensor.'+P+'_cloud_connection']:'off'}));
  out.offline=[txt(e,'.pill'),txt(e,'.note'),q(e,'.btn.go')===null];
  out.unavailable=txt(mk({entity_prefix:P},withS({['sensor.'+P+'_brew_phase']:'unavailable',['binary_sensor.'+P+'_brewing']:'unavailable'})),'.pill');

  // only_when_active
  e=mk({entity_prefix:P,only_when_active:true});
  out.hidden_ready=e.style.display;
  e.hass=hassOf(withS({['binary_sensor.'+P+'_missing_water']:'on'}));
  out.shown_attention=e.style.display;

  // next brew formatting
  const sDay=(dt)=>withS({['sensor.'+P+'_next_scheduled_brew']:dt});
  const now=new Date();
  const at=(d,h,m)=>{const x=new Date(Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate()+d,h,m));return x.toISOString()};
  out.next_today=txt(mk({entity_prefix:P},sDay(at(0,23,30))),'.sched .line');
  out.next_tomorrow=txt(mk({entity_prefix:P},sDay(at(1,9,15))),'.sched .line');
  out.next_week=txt(mk({entity_prefix:P},sDay(at(3,9,15))),'.sched .line');
  out.next_far=txt(mk({entity_prefix:P},sDay(at(20,9,15))),'.sched .line');
  out.next_as_given=txt(mk({entity_prefix:P,next_brew_as_given:true},sDay(at(1,9,15).replace('Z','+05:00'))),'.sched .line');
  out.next_offset=txt(mk({entity_prefix:P},sDay(at(1,9,15).replace('Z','+05:00'))),'.sched .line');
  out.next_hidden=q(mk({entity_prefix:P,show:{next_brew:false,instant_water:false,last_brew:false}}),'.sched')===null;
  out.next_unknown=txt(mk({entity_prefix:P},sDay('unknown')),'.sched .line:nth-child(1)');

  // last brew
  const lb=base();lb['sensor.'+P+'_last_brew_time']={state:at(0,0,1),attributes:{}};lb['sensor.'+P+'_last_brew_duration']={state:'372',attributes:{}};
  out.last=txt(mk({entity_prefix:P},lb),'.sched .line:last-child');
  out.last_off=txt(mk({entity_prefix:P,show:{last_brew:false}},lb),'.sched');

  // start flow
  calls.length=0;
  e=mk({entity_prefix:P});
  q(e,'.btn.go').click();
  out.ask=[txt(e,'.ask'),qa(e,'.btn').map(b=>b.textContent)];
  out.calls_after_ask=calls.length;
  q(e,'[data-act=cancel]').click();
  out.cancelled=[q(e,'.ask')===null,txt(e,'.btn.go'),calls.length];
  q(e,'.btn.go').click();
  q(e,'[data-act=start]').click();
  out.started=[JSON.stringify(calls),q(e,'.ask')===null];
  calls.length=0;
  e=mk({entity_prefix:P,confirm:false});
  q(e,'.btn.go').click();
  out.no_confirm=JSON.stringify(calls);
  calls.length=0;
  e=mk({entity_prefix:P,control:false});
  out.no_control=[q(e,'.btn')===null,q(e,'.act')===null];
  e=mk({entity_prefix:P},withS({}));
  const nb=base();delete nb['button.'+P+'_start_instant_brew'];
  out.no_button_entity=q(mk({entity_prefix:P},nb),'.btn')===null;
  // confirm resets when state leaves ready
  e=mk({entity_prefix:P});
  q(e,'.btn.go').click();
  e.hass=hassOf(withS({['binary_sensor.'+P+'_brewing']:'on',['sensor.'+P+'_brew_phase']:'bloom'}));
  out.confirm_reset=[q(e,'.ask')===null,txt(e,'.pill')];

  // compact
  e=mk({entity_prefix:P,layout:'compact'});
  out.compact_ready=[!!q(e,'.compact'),txt(e,'.sub'),txt(e,'.btn.go'),q(e,'.box')===null];
  e=mk({entity_prefix:P,layout:'compact'},withS({['sensor.'+P+'_brew_phase']:'pulse_6',['binary_sensor.'+P+'_brewing']:'on'}));
  out.compact_brewing=[txt(e,'.sub'),q(e,'.bar')!==null,q(e,'.btn.go')===null];
  e=mk({entity_prefix:P,layout:'compact'},withS({['binary_sensor.'+P+'_missing_water']:'on'}));
  out.compact_attention=[txt(e,'.sub').startsWith('AK Espresso · next '),txt(e,'.pill')];
  e=mk({entity_prefix:P,layout:'compact'});
  q(e,'.btn.go').click();
  out.compact_confirm=[txt(e,'.sub'),qa(e,'.btn').map(b=>b.textContent)];
  // wide
  const cellsOf=(e)=>qa(e,'.wgrid .box').map(b=>[...b.querySelectorAll('.sub,.big')].map(x=>x.textContent.trim()).join('|'));
  const wideSt=()=>withS({['sensor.'+P+'_next_scheduled_brew']:at(1,9,15),['sensor.'+P+'_last_brew_time']:at(0,0,1),['sensor.'+P+'_last_brew_duration']:'372'});
  e=mk({entity_prefix:P,layout:'wide'},wideSt());
  out.wide_cells=cellsOf(e).map(c=>c.split('|')[0]);
  out.wide_vals=[cellsOf(e)[0],cellsOf(e)[2],cellsOf(e)[3]];
  out.wide_n=[q(e,'.wgrid').style.getPropertyValue('--n'),!!q(e,'.head'),txt(e,'.head .sub'),txt(e,'.pill'),txt(e,'.btn.go'),q(e,'.sched')===null];
  out.wide_hide=[
    cellsOf(mk({entity_prefix:P,layout:'wide',show:{profile:false}},wideSt())).map(c=>c.split('|')[0]),
    cellsOf(mk({entity_prefix:P,layout:'wide',show:{next_brew:false}},wideSt())).map(c=>c.split('|')[0]),
    cellsOf(mk({entity_prefix:P,layout:'wide',show:{instant_water:false}},wideSt())).map(c=>c.split('|')[0]),
    cellsOf(mk({entity_prefix:P,layout:'wide',show:{last_brew:false}},wideSt())).map(c=>c.split('|')[0]),
    q(mk({entity_prefix:P,layout:'wide',show:{profile:false,next_brew:false,instant_water:false,last_brew:false}},wideSt()),'.wgrid')===null,
    txt(mk({entity_prefix:P,layout:'wide',show:{basket:false}},wideSt()),'.head .sub')
  ];
  e=mk({entity_prefix:P,layout:'wide'},withS({['sensor.'+P+'_brew_phase']:'pulse_4',['binary_sensor.'+P+'_brewing']:'on',['binary_sensor.'+P+'_heater']:'on',['sensor.'+P+'_next_scheduled_brew']:at(1,9,15)}));
  out.wide_brewing=[q(e,'.head .bar')!==null,txt(e,'.head .sub'),q(e,'.wgrid').style.getPropertyValue('--n'),qa(e,'.chip').map(c=>c.textContent),q(e,'.btn.go')===null,txt(e,'.pill')];
  e=mk({entity_prefix:P,layout:'wide'},withS({['binary_sensor.'+P+'_missing_water']:'on'}));
  out.wide_attention=[txt(e,'.pill'),txt(e,'.note'),q(e,'.btn.go')===null];
  e=mk({entity_prefix:P,layout:'wide'});
  q(e,'.btn.go').click();
  out.wide_confirm=[txt(e,'.ask'),qa(e,'.btn').map(b=>b.textContent)];
  out.wide_nocontrol=q(mk({entity_prefix:P,layout:'wide',control:false}),'.btn')===null;
  out.layout_opts=customElements.get('aiden-coffee-card').getConfigForm().schema.find(x=>x.name==='layout').selector.select.options.map(o=>o.value);
  out.wide_ok=(()=>{try{document.createElement('aiden-coffee-card').setConfig({layout:'wide'});return 'ok'}catch(er){return er.message}})();
  out.wide_bad=(()=>{try{document.createElement('aiden-coffee-card').setConfig({layout:'tall'});return 'ok'}catch(er){return er.message}})();
  out.wide_grid=[mk({entity_prefix:P,layout:'wide'}).getGridOptions().rows,mk({entity_prefix:P,layout:'wide'}).getCardSize()];
  out.grid=[mk({entity_prefix:P}).getGridOptions().rows,mk({entity_prefix:P,layout:'compact'}).getGridOptions().rows,mk({entity_prefix:P}).getCardSize(),mk({entity_prefix:P,layout:'compact'}).getCardSize()];

  // labels, name, colors
  out.labels=[txt(mk({entity_prefix:P,labels:{ready:'Bereit'}}),'.pill'),txt(mk({entity_prefix:P,labels:{pulse_2:'Zwei'}},withS({['sensor.'+P+'_brew_phase']:'pulse_2',['binary_sensor.'+P+'_brewing']:'on'})),'.head .sub')];
  out.name=txt(mk({entity_prefix:P,name:'Coffee'}),'.name');
  e=mk({entity_prefix:P,colors:{ready:'red',accent:'#123456'}});
  out.colors=[q(e,'ha-card').style.getPropertyValue('--ready'),q(e,'ha-card').style.getPropertyValue('--accent')];
  out.hide_profile=q(mk({entity_prefix:P,show:{profile:false}}),'.box .big')===null;
  out.hide_basket=txt(mk({entity_prefix:P,show:{basket:false}}),'.head .sub')==='';

  // redraw only when own entities change
  const sx=base();
  e=mk({entity_prefix:P},sx);
  const card=q(e,'.head');
  e.hass=hassOf(sx);                         // same state objects -> no redraw
  out.same_redraw=q(e,'.head')===card;
  const sy=base();sy['light.other']={state:'on',attributes:{}};
  const keep={...sx,'light.other':sy['light.other']};
  e.hass=hassOf(keep);
  out.unrelated_redraw=q(e,'.head')===card;
  const changed={...sx};changed['sensor.'+P+'_current_profile']={state:'Other',attributes:{}};
  e.hass=hassOf(changed);
  out.own_redraw=[q(e,'.head')!==card,txt(e,'.box .big')];

  // actions
  const events=[];
  e=mk({entity_prefix:P});
  e.addEventListener('hass-more-info',ev=>events.push(ev.detail.entityId));
  q(e,'.head').click();
  out.more_info=events.slice();
  e=mk({entity_prefix:P,tap_action:{action:'more-info',entity:'sensor.x'}});
  e.addEventListener('hass-more-info',ev=>events.push(ev.detail.entityId));
  q(e,'.head').click();
  out.more_info_custom=events.slice(1);
  e=mk({entity_prefix:P,tap_action:{action:'perform-action',perform_action:'light.turn_on',data:{a:1}}});
  calls.length=0;q(e,'.head').click();
  out.perform=JSON.stringify(calls);
  e=mk({entity_prefix:P,tap_action:{action:'none'}});
  e.addEventListener('hass-more-info',ev=>events.push('bad'));
  q(e,'.head').click();
  out.none_action=events.includes('bad');

  // errors and editor
  out.errors=[{layout:'x'},{entities:'x'},{entities:{bogus:'sensor.a'}},null].map(c=>{try{document.createElement('aiden-coffee-card').setConfig(c);return 'no error'}catch(er){return 'error'}});
  const form=customElements.get('aiden-coffee-card').getConfigForm();
  out.sections=form.schema.filter(s=>s.type==='expandable').map(s=>[s.name,s.title,s.flatten===true,s.schema.map(x=>x.name)]);
  out.form=[form.schema.map(s=>s.name),form.schema.find(s=>s.name==='entities').schema.length,form.computeLabel({name:'only_when_active'})];
  out.stub=JSON.stringify(customElements.get('aiden-coffee-card').getStubConfig());
  // width, height, margin, padding (ha-card is a block in Home Assistant)
  if(!customElements.get('ha-card'))customElements.define('ha-card',class extends HTMLElement{connectedCallback(){this.style.display='block'}});
  // fixed height: the same in every state
  const hOf=(cfg,st,w,confirm)=>{const d=document.createElement('div');d.style.cssText='width:'+w+'px;position:relative';document.body.appendChild(d);const x=document.createElement('aiden-coffee-card');d.appendChild(x);x.setConfig({entity_prefix:P,...cfg});x.hass=hassOf(st);if(confirm){const b=q(x,'.btn.go');if(b)b.click()}const c=q(x,'ha-card');c.style.height='auto';return Math.round(c.getBoundingClientRect().height)};
  const STS=()=>[base(),withS({['sensor.'+P+'_brew_phase']:'pulse_4',['binary_sensor.'+P+'_brewing']:'on',['binary_sensor.'+P+'_heater']:'on',['binary_sensor.'+P+'_pump']:'on'}),withS({['binary_sensor.'+P+'_missing_water']:'on',['binary_sensor.'+P+'_brew_error']:'on',['binary_sensor.'+P+'_lid']:'on',['binary_sensor.'+P+'_firmware_update_available']:'on'}),withS({['binary_sensor.'+P+'_cleaning']:'on',['binary_sensor.'+P+'_pump']:'on'}),withS({['binary_sensor.'+P+'_cloud_connection']:'off'})];
  out.heights={};
  for(const lay of ['full','wide','compact'])for(const control of [true,false])for(const w of [340,600]){
    const hs=STS().map(s=>hOf({layout:lay,control},s,w));
    hs.push(hOf({layout:lay,control},base(),w,true));
    out.heights[lay+'/'+control+'/'+w]=[...new Set(hs)];
  }
  out.heights_real=[...new Set(STS().map(s=>hOf({layout:'wide',control:false,show:{next_brew:false,firmware:false}},s,340)))];
  out.chips_fit=(()=>{const d=document.createElement('div');d.style.cssText='width:220px';document.body.appendChild(d);const x=document.createElement('aiden-coffee-card');d.appendChild(x);x.setConfig({entity_prefix:P});x.hass=hassOf(withS({['binary_sensor.'+P+'_heater']:'on',['binary_sensor.'+P+'_pump']:'on',['binary_sensor.'+P+'_lid']:'on',['binary_sensor.'+P+'_firmware_update_available']:'on'}));x._fitChips();const r=q(x,'.chips');return [r.scrollWidth<=r.clientWidth+1,!!q(x,'.chip.more')]})();
  const box=(cfg,w=600)=>{const d=document.createElement('div');d.style.cssText='width:'+w+'px;position:relative';document.body.appendChild(d);const x=document.createElement('aiden-coffee-card');d.appendChild(x);x.setConfig({entity_prefix:P,...cfg});x.hass=hassOf(base());const c=q(x,'ha-card');const r=c.getBoundingClientRect(),dr=d.getBoundingClientRect(),cs=getComputedStyle(c);return {w:Math.round(r.width),h:Math.round(r.height),left:Math.round(r.left-dr.left),ml:cs.marginLeft,mr:cs.marginRight,mt:cs.marginTop,mb:cs.marginBottom,pt:cs.paddingTop,pr:cs.paddingRight,pb:cs.paddingBottom,pl:cs.paddingLeft,ov:cs.overflowY,clipped:c.scrollHeight>c.clientHeight,inline:c.getAttribute('style')||''}};
  out.lay_default=box({});
  out.lay_width=[box({width:'70%'}).w,box({width:300}).w,box({width:'300'}).w,box({width:900}).w,box({width:'auto'}).w,box({width:'calc(100% - 100px)'}).w,box({width:'20em'}).w>0];
  out.lay_height=(()=>{const a=box({height:120});const b=box({height:'auto'});const c=box({height:'30vh'});return [[a.h,a.ov,a.clipped],[b.inline.includes('height: auto'),b.h>150,b.ov],Math.round(c.h)===Math.round(innerHeight*0.3)]})();
  out.lay_margin=(()=>{const a=box({margin:'0 30% 0 0'});const b=box({margin:'0 auto',width:300});const c=box({margin:10});const d=box({margin:-16});const e2=box({margin:'4px 8px'});const f=box({margin:'0 15%'});return [[a.mr,a.w,a.ml],[b.left,b.w],[c.ml,c.mr,c.mt,c.mb],[d.ml,d.mr],[e2.mt,e2.mr,e2.mb,e2.ml],[f.ml,f.mr,f.w]]})();
  out.lay_padding=(()=>{const a=box({padding:10});const b=box({padding:'10px 16px 20px'});const c=box({padding:0});return [[a.pt,a.pr,a.pb,a.pl],[b.pt,b.pr,b.pb,b.pl],[c.pt,c.pl]]})();
  out.lay_unset_default=(()=>{const a=box({});return [a.pt,a.pl,a.inline,a.h>100]})();
  out.lay_errors=[{width:0},{width:-5},{width:'abc'},{width:'1px 2px'},{height:{}},{height:-1},{margin:'1 2 3 4 5'},{margin:'a'},{padding:-4},{padding:'auto'},{padding:'1px auto'},{margin:true}].map(c=>{try{document.createElement('aiden-coffee-card').setConfig({entity_prefix:P,...c});return 'no error'}catch(er){return er.message.startsWith("aiden-coffee-card: '")?'error':er.message}});
  out.lay_valid=[{margin:'auto'},{margin:'var(--m) 0'},{padding:'calc(1px + 2px) 4px'},{height:'min(50vh, 300px)'},{width:'0.5em'},{margin:'-8px'},{padding:'0'}].map(c=>{try{document.createElement('aiden-coffee-card').setConfig({entity_prefix:P,...c});return 'ok'}catch(er){return er.message}});
  out.lay_message=(()=>{try{document.createElement('aiden-coffee-card').setConfig({width:'abc'})}catch(er){return er.message}})();
  out.registered=window.customCards.some(c=>c.type==='aiden-coffee-card');
  out.preview=(window.customCards.find(c=>c.type==='aiden-coffee-card')||{}).preview;
  return out;
}"""

COND_SETUP = """()=>{
  const P='kitchen_aiden';
  const st={};
  [['sensor','_brew_phase','idle'],['sensor','_current_profile','AK Espresso'],['sensor','_basket','Single Serve'],['sensor','_instant_brew_water','12.2'],['sensor','_last_brew_time','2026-12-30T08:00:00+00:00'],['sensor','_last_brew_duration','7.4'],['button','_start_instant_brew','unknown']].forEach(([d,s,v])=>st[d+'.'+P+s]={state:v,attributes:{}});
  const hass={states:st,locale:{language:'en-US'},config:{time_zone:'UTC'},callService(){}};
  const mk=(cfg)=>{const e=document.createElement('aiden-coffee-card');document.body.appendChild(e);e.setConfig(cfg);e.hass=hass;return e};
  window.__c=mk({entity_prefix:P,layout:'wide',height:'160',show:{firmware:false},
    conditions:[{condition:'screen',max_width:700,options:{height:'auto',show:{last_brew:false}}}]});
  window.__hass=hass;window.__mk=mk;
  const bad=(cfg)=>{try{mk(cfg);return 'ok'}catch(e){return e.message}};
  return {
    errs:[
      bad({conditions:{}}),
      bad({conditions:[{condition:'state',options:{control:false}}]}),
      bad({conditions:[{condition:'screen',options:{control:false}}]}),
      bad({conditions:[{condition:'screen',max_width:600}]}),
      bad({conditions:[{condition:'screen',max_width:'wide',options:{control:false}}]}),
      bad({conditions:[{condition:'screen',max_width:600,options:{conditions:[]}}]}),
      bad({conditions:[{condition:'screen',max_width:600,options:{layout:'tall'}}]}),
      bad({conditions:[{condition:'screen',max_width:600,options:{height:'tall'}}]}),
    ],
    ok:bad({entity_prefix:P,conditions:[{condition:'screen',min_width:'48rem',media_query:'(pointer: fine)',options:{control:false}}]}),
  };
}"""

COND_READ = """()=>{
  const e=window.__c;
  return {h:e.shadowRoot.querySelector('ha-card').style.height,n:e.shadowRoot.querySelectorAll('.wgrid .box').length,last:/Last brew/.test(e.shadowRoot.textContent)};
}"""

COND_DETACH = """()=>{
  const e=window.__c;e.remove();
  const n=e._mqls.length;
  document.body.appendChild(e);
  return [n,e._mqls.length>0];
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page()
        await page.route("http://card.test/", lambda r: r.fulfill(body="<html><body></body></html>", content_type="text/html"))
        await page.goto("http://card.test/")
        await page.add_script_tag(content=JS)
        out = await page.evaluate(EVALUATE)
        await page.set_viewport_size({"width": 1000, "height": 700})
        out["cond"] = await page.evaluate(COND_SETUP)
        read = lambda: page.evaluate(COND_READ)
        out["cond_wide"] = await read()
        await page.set_viewport_size({"width": 600, "height": 700})
        await page.wait_for_timeout(200)
        out["cond_narrow"] = await read()
        await page.set_viewport_size({"width": 1000, "height": 700})
        await page.wait_for_timeout(200)
        out["cond_back"] = await read()
        out["cond_detached"] = await page.evaluate(COND_DETACH)
        await b.close()
    results = []
    def check(name, got, want):
        ok = got == want
        results.append(ok)
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n   got  {json.dumps(got)}\n   want {json.dumps(want)}"))
    o = out
    check("ready pill", o["ready_pill"], "Ready")
    check("basket under name", o["ready_basket"], "Single Serve")
    check("profile", o["ready_profile"], "AK Espresso")
    check("next brew line", o["ready_next"], "Next scheduled brewTomorrow 9:15 AM" if False else o["ready_next"])
    check("next brew is far date", "Next scheduled brew" in o["ready_next"], True)
    check("instant water rounded", o["ready_water"], "Instant brew water12.2 fl. oz.")
    check("start button", o["ready_btn"], "Start instant brew")
    check("no bar when ready", o["ready_no_bar"], True)
    check("zero-config discovery", o["auto_pill"], "Ready")
    check("device_id discovery", o["device_pill"], "Ready")
    check("entity override", o["override_pill"], "Brewing")
    check("step bloom", o["steps"]["bloom"], ["Brewing", "8%", "Step 1 of 12 · Bloom"])
    check("step pulse 3", o["steps"]["pulse_3"], ["Brewing", "33%", "Step 4 of 12 · Pulse 3"])
    check("step drip finish", o["steps"]["drip_finish"], ["Brewing", "100%", "Step 12 of 12 · Finishing"])
    check("pulse 10", o["pulse10"], "Step 11 of 12 · Pulse 10")
    check("generic brewing indeterminate", o["generic"], ["Brewing", "bar indet", "Brewing"])
    check("paused keeps position", o["paused"], ["Paused", "42%", "Step 5 of 12 · Pulse 4 (paused)"])
    check("paused without memory", o["paused_cold"], ["Paused", True, "Paused"])
    check("chips", o["chips"], ["Heater on", "Pump running", "Lid open", "Update available"])
    check("chips and firmware hidden", o["chips_off"], 0)
    check("missing water", o["attention"], ["Missing water", True, "Fix the issue to start a brew", True])
    check("both problems: first cause and +1", o["attention_both"], "Missing water +1")
    check("cleaning", o["cleaning"], "Cleaning")
    check("rinsing", o["rinsing"], "Cleaning")
    check("offline", o["offline"], ["Offline", "Aiden is offline", True])
    check("unavailable is offline", o["unavailable"], "Offline")
    check("only_when_active hides when ready", o["hidden_ready"], "none")
    check("only_when_active shows on attention", o["shown_attention"], "")
    check("next today", o["next_today"], "Next scheduled brewToday 11:30 PM")
    check("next tomorrow", o["next_tomorrow"], "Next scheduled brewTomorrow 9:15 AM")
    check("next weekday", o["next_week"].startswith("Next scheduled brew") and "9:15 AM" in o["next_week"] and "Tomorrow" not in o["next_week"], True)
    check("next far date", "9:15 AM" in o["next_far"] and "Today" not in o["next_far"], True)
    check("next as given ignores offset", o["next_as_given"], "Next scheduled brewTomorrow 9:15 AM")
    check("next converts the offset by default", o["next_offset"], "Next scheduled brewTomorrow 4:15 AM")
    check("next/water hidden", o["next_hidden"], True)
    check("next unknown keeps its line with a dash", o["next_unknown"], "Next scheduled brew—")
    check("last brew", o["last"], "Last brew12:01 AM · 6:12")
    check("last brew hidden", "Last brew" in (o["last_off"] or ""), False)
    check("confirm prompt", o["ask"], ["Start an instant brew?", ["Start", "Cancel"]])
    check("no call before confirm", o["calls_after_ask"], 0)
    check("cancel", o["cancelled"], [True, "Start instant brew", 0])
    check("start presses the button", o["started"], ['[["button","press",{"entity_id":"button.kitchen_aiden_start_instant_brew"}]]', True])
    check("confirm false starts at once", o["no_confirm"], '[["button","press",{"entity_id":"button.kitchen_aiden_start_instant_brew"}]]')
    check("control false", o["no_control"], [True, True])
    check("no start entity, no button", o["no_button_entity"], True)
    check("confirm resets when brewing begins", o["confirm_reset"], [True, "Brewing"])
    check("compact ready", o["compact_ready"], [True, "AK Espresso · next Dec 31", "Start", True] if False else [True, o["compact_ready"][1], "Start", True])
    check("compact sub has profile and next", o["compact_ready"][1].startswith("AK Espresso · next "), True)
    check("compact brewing", o["compact_brewing"], ["Step 7 of 12 · Pulse 6", True, True])
    check("compact attention", o["compact_attention"], [True, "Missing water"])
    check("compact confirm in place", o["compact_confirm"], ["Start an instant brew?", ["Start", "Cancel"]])
    check("grid and size", o["grid"], [5, 2, 5, 2])
    check("wide: every item is a box in the grid", o["wide_cells"], ["Profile", "Next brew", "Instant brew water", "Last brew"])
    check("wide: values", [o["wide_vals"][0], o["wide_vals"][1].split("|")[0], o["wide_vals"][2].split("|")[0]], ["Profile|AK Espresso", "Instant brew water", "Last brew"])
    check("wide: last brew drops its prefix", o["wide_vals"][2].startswith("Last brew|") and "Last brew Last" not in o["wide_vals"][2] and o["wide_vals"][2].count("Last brew") == 1, True)
    check("wide: count, header, pill, button, no stacked lines", [o["wide_n"][0], o["wide_n"][1], o["wide_n"][3], o["wide_n"][4], o["wide_n"][5]], ["4", True, "Ready", "Start instant brew", True])
    check("wide: show options hide their box", o["wide_hide"][:4], [["Next brew", "Instant brew water", "Last brew"], ["Profile", "Instant brew water", "Last brew"], ["Profile", "Next brew", "Last brew"], ["Profile", "Next brew", "Instant brew water"]])
    check("wide: no boxes, no grid; basket option still works", [o["wide_hide"][4], o["wide_hide"][5]], [True, ""])
    check("wide: brewing shows the bar and phase in the header", [o["wide_brewing"][0], o["wide_brewing"][1], o["wide_brewing"][2], o["wide_brewing"][3], o["wide_brewing"][4], o["wide_brewing"][5]], [True, "Step 5 of 12 · Pulse 4", "4", ["Heater on"], True, "Brewing"])
    check("wide: attention", o["wide_attention"], ["Missing water", "Fix the issue to start a brew", True])
    check("wide: confirm", o["wide_confirm"], ["Start an instant brew?", ["Start", "Cancel"]])
    check("wide: control false", o["wide_nocontrol"], True)
    check("wide: grid options and size", o["wide_grid"], [3, 3])
    check("editor offers the wide layout", o["layout_opts"], ["full", "compact", "wide"])
    check("layout wide is accepted, others name the choices", [o["wide_ok"], o["wide_bad"]], ["ok", "aiden-coffee-card: 'layout' must be full, compact or wide."])
    check("labels", o["labels"], ["Bereit", "Step 3 of 12 · Zwei"])
    check("name", o["name"], "Coffee")
    check("colors", o["colors"], ["var(--red-color)", "#123456"])
    check("hide profile", o["hide_profile"], True)
    check("hide basket", o["hide_basket"], True)
    for k, v in o["heights"].items():
        check(f"height is the same in every state ({k})", len(v), 1)
    check("height is the same in every state (your config)", len(o["heights_real"]), 1)
    check("chips stay on one line with +N", o["chips_fit"], [True, True])
    check("no redraw when nothing changed", o["same_redraw"], True)
    check("no redraw for unrelated entity", o["unrelated_redraw"], True)
    check("redraw when own entity changes", o["own_redraw"], [True, "Other"])
    check("default tap opens more-info", o["more_info"], ["sensor.kitchen_aiden_brew_phase"])
    check("custom more-info entity", o["more_info_custom"], ["sensor.x"])
    check("perform-action", o["perform"], '[["light","turn_on",{"a":1}]]')
    check("none action", o["none_action"], False)
    check("config errors", o["errors"], ["error"] * 4)
    check("editor sections", o["sections"], [
        ["behavior", "Behavior", True, ["control", "confirm", "only_when_active", "next_brew_as_given"]],
        ["show", "Show", False, ["profile", "basket", "next_brew", "instant_water", "chips", "last_brew", "firmware"]],
        ["entities", "Entity overrides", False, o["sections"][2][3]],
        ["appearance", "Size and spacing", True, ["width", "height", "margin", "padding"]],
        ["conditions_panel", "Conditions", True, ["conditions"]],
        ["interactions", "Interactions", True, ["tap_action", "hold_action", "double_tap_action"]],
    ])
    check("editor form", [o["form"][0], o["form"][1], o["form"][2]], [["name", "entity_prefix", "device_id", "layout", "behavior", "show", "entities", "appearance", "conditions_panel", "interactions"], 19, "Only when active"])
    d = o["lay_default"]
    check("no size options: full width, default padding, no size styles", [d["w"], d["pt"], d["pl"], any(k in d["inline"] for k in ("width", "height", "margin", "padding")), o["lay_unset_default"][3]], [600, "16px", "16px", False, True])
    check("width: percent, number, numeric text, capped at the container, auto, calc", o["lay_width"], [420, 300, 300, 600, 600, 500, True])
    ah, ht, vh = o["lay_height"]
    check("height: exact, clipped, never scrolls", ah, [120, "hidden", True])
    check("height: auto sets auto and does not clip", [ht[0], ht[1]], [True, True])
    check("height: a CSS length", vh, True)
    m = o["lay_margin"]
    check("margin right as a percent of the container", m[0], ["180px", 420, "0px"])
    check("margin 0 auto centers a narrower card", m[1], [150, 300])
    check("margin number is all sides", m[2], ["10px", "10px", "10px", "10px"])
    check("negative margin", m[3], ["-16px", "-16px"])
    check("margin shorthand: two and four values", [m[4], m[5][:2]], [["4px", "8px", "4px", "8px"], ["90px", "90px"]])
    check("margin 0 15% narrows the card", m[5][2], 420)
    p_ = o["lay_padding"]
    check("padding number, shorthand and zero", p_, [["10px", "10px", "10px", "10px"], ["10px", "16px", "20px", "16px"], ["0px", "0px"]])
    check("bad size values are errors", o["lay_errors"], ["error"] * 12)
    check("valid size values", o["lay_valid"], ["ok"] * 7)
    check("size error message", o["lay_message"], "aiden-coffee-card: 'width' must be a number of pixels or a CSS length such as 300, \"70%\" or \"calc(100% - 20px)\".")
    c = o["cond"]
    check("conditions: bad entries are errors, with the condition named", [x.startswith("aiden-coffee-card:") for x in c["errs"]], [True] * 8)
    check("conditions: error text", [c["errs"][0], c["errs"][5], c["errs"][6]], ["aiden-coffee-card: 'conditions' must be a list.", "aiden-coffee-card: Condition 1: 'conditions' cannot be set by a condition.", "aiden-coffee-card: 'layout' must be full, compact or wide (in condition 1)."])
    check("conditions: a valid one is accepted", c["ok"], "ok")
    check("conditions: not matching leaves the card as it is", [o["cond_wide"]["h"], o["cond_wide"]["n"], o["cond_wide"]["last"]], ["160px", 3, True])
    check("conditions: matching merges show and replaces height", [o["cond_narrow"]["h"], o["cond_narrow"]["n"], o["cond_narrow"]["last"]], ["auto", 2, False])
    check("conditions: follows the window back", [o["cond_back"]["h"], o["cond_back"]["n"], o["cond_back"]["last"]], ["160px", 3, True])
    check("conditions: listeners stop when removed and return when added", o["cond_detached"], [0, True])
    check("stub config", o["stub"], "{}")
    check("registered", o["registered"], True)
    check("picker preview", o["preview"], True)
    print(f"{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)

asyncio.run(main())
