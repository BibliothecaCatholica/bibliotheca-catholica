/* Bibliotheca Catholica: rights badges (v16). See AGENTS.md, "Rights badges", and #/rights.
 * Five statuses; download and reader buttons appear ONLY for the first three (hostable):
 *   public_domain_us · open_license · permission_granted · link_only · unknown
 * Reading-room editions get their status from data/library.json (edition() below); an unrecognized one is link only.
 * Not legal advice.
 */
(function(root){
'use strict';
var STATUSES={
  public_domain_us:{label:'Public domain (US)',hostable:true},
  open_license:{label:'Open license',hostable:true},
  permission_granted:{label:'Permission granted',hostable:true},
  link_only:{label:'Link only',hostable:false},
  unknown:{label:'Unknown',hostable:false}
};
var ORDER=['public_domain_us','open_license','permission_granted','link_only','unknown'];
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function hostable(status){return !!(STATUSES[status]&&STATUSES[status].hostable)}
/* edition(e): a reading-room edition in data/library.json. Hosted texts were checked under the
   hosting rule (docs/PROJECT-RULES.md rule 1) before they were added; the rights line names the basis.
   Everything else on a work page is a link to its source. */
function edition(e){
  if(!e||e.access==='reference')return null;
  if(e.text&&/^Public domain in the USA/.test(e.rights||'')&&e.checked)return {status:'public_domain_us',evidence:(e.note?e.note+' ':'')+e.rights,checked:e.checked};
  if(e.text&&/^Open license/.test(e.rights||'')&&e.checked)return {status:'open_license',evidence:(e.note?e.note+' ':'')+e.rights,checked:e.checked};
  if(e.text&&/^Permission granted/.test(e.rights||'')&&e.checked)return {status:'permission_granted',evidence:(e.note?e.note+' ':'')+e.rights,checked:e.checked};
  return {status:'link_only',evidence:(e.rights||'')+' Read it at the source.',checked:e.checked||''}}
function title(x){return STATUSES[x.status].label+'. '+x.evidence+(x.checked?' Checked '+x.checked+'.':'')+' Not legal advice.'}
/* badge(x): calm, factual pill linking to #/rights, with the evidence and the checked date in its tooltip. */
function badge(x){if(!x)return '';return ' <a class="rights-badge rb-'+x.status.replace(/_/g,'-')+'" href="#/rights" data-rights="'+x.status+'" title="'+esc(title(x))+'"><span class="rb-k">Rights:</span> '+esc(STATUSES[x.status].label)+'</a>'}
var API={STATUSES:STATUSES,ORDER:ORDER,hostable:hostable,edition:edition,badge:badge,title:title};
root.BCRights=API;
if(typeof module!=='undefined'&&module.exports)module.exports=API;
})(typeof window!=='undefined'?window:globalThis);
