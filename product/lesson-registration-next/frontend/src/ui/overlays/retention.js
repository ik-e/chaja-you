import { el } from '../dom.js';
import { openModal } from '../modal.js';

const decided = s => s?.background_access === true || s?.background_access_decided === true;
const confirmed = r => r.read_status === 'confirmed' || r.external_effect === 'confirmed';

/**
 * Only a server-confirmed result of a work that requested a login qualifies.
 * Settings are fetched again before presenting consent; no auth cookie/token
 * or external payload is read, persisted or copied by this component.
 */
export function createRetentionPrompt({ api, toast, store, isCurrent = () => true }) {
  let epoch = 0, opening = false, modal = null, retryTimer = null;
  const key = 'cju.retention-login-pending';
  const pending = () => {
    try {
      const data=JSON.parse(store.getItem(key) || '{}');
      return Object.fromEntries(Object.entries(data??{}).filter(([id,ids])=>Number.isSafeInteger(Number(id))&&Array.isArray(ids)&&ids.every(Number.isSafeInteger)).slice(-50));
    } catch { return {}; }
  };
  const remember = (all) => { if (Object.keys(all).length) store.remember(key, JSON.stringify(all)); else store.forget(key); };
  function clear() {
    epoch++; opening = false;
    if (retryTimer !== null) clearTimeout(retryTimer);
    retryTimer = null;
    modal?.setBusy(false); modal?.close('cancel'); modal = null;
    store.forget(key);
  }
  function observe(workId, response) {
    if (!response?.ok || !Number.isSafeInteger(workId)) return;
    const data=response.data;
    const all=pending();
    if (data.status === 'interaction_required' && Number.isSafeInteger(data.interaction?.platform_id)) {
      const ids=new Set(all[workId] || []);
      ids.add(data.interaction.platform_id);
      all[workId]=[...ids]; remember(all);
    }
    const ids=all[workId] || [];
    // target_progress may confirm the first completed target of a multi-platform work.
    const rows=data.status==='ended'?(data.results || []):(data.target_progress || []).filter(x=>x.state==='ended');
    const success=rows.some(x=>ids.includes(x.platform_id) && confirmed(x));
    if (data.status==='ended' || success) { delete all[workId]; remember(all); }
    if (success) void ask();
  }
  async function ask() {
    if (opening || modal) return;
    const mine=epoch; opening=true;
    const still=()=>mine===epoch && isCurrent();
    const r=await api.call('A02');
    if(!still() || !r.ok || decided(r.data.settings)) { if(mine===epoch)opening=false; return; }
    // Run after the current login modal closes; avoid stacking above an
    // unrelated approval/consent modal. The work itself continues regardless.
    let waits=0;
    function show() {
      retryTimer=null;
      if(!still()){if(mine===epoch)opening=false;return;}
      if(document.querySelector('dialog[open]')){
        if(++waits<60)retryTimer=setTimeout(show,250);else opening=false;
        return;
      }
      opening=false;
      let uncertain=false;
      async function save(next,m){
        if(!still())return;
        m.setBusy(true,'설정을 저장하고 있습니다.');
        // In an ambiguous response, read the account before permitting another
        // explicit attempt. Never automatically resend a preference change.
        let result;
        if(!uncertain){
          const current=await api.call('A02');
          if(!still())return;
          if(!current.ok){m.setBusy(false,'현재 보관 설정을 확인하지 못했습니다. 다시 확인하거나 창을 닫아 주세요.',{error:true});return;}
          if(decided(current.data.settings)){m.setBusy(false);m.close('done');return;}
          result=await api.call('A05',{body:{background_access:next}});
        }
        if(!still())return;
        if(!result?.ok && (uncertain || result?.effect==='unknown')){
          uncertain=true;
          result=await api.call('A02');
          if(!still())return;
          if(result.ok)uncertain=false;
        }
        const s=result?.data?.settings;
        if(result?.ok && decided(s) && s.background_access===next){
          m.setBusy(false);m.close('done');
          toast?.show(next?'플랫폼 인증 정보 보관을 켰습니다.':'플랫폼 인증 정보를 보관하지 않습니다.','ok');
          return;
        }
        m.setBusy(false,uncertain?'저장 여부를 확인하지 못했습니다. 다시 확인하거나 창을 닫아 주세요.':'설정을 저장하지 못했습니다. 현재 업무는 계속 진행됩니다.',{error:true});
      }
      modal=openModal({
        title:'다음 업무에도 로그인 상태를 유지할까요?',
        focusCancel:true,
        body:[el('p',{},'동의하면 이후 플랫폼 로그인 상태를 보관하고 등록물 상태를 정기적으로 확인합니다. 비밀번호와 인증번호는 저장하지 않습니다.'),
          el('p',{class:'ui-sub'},'현재 업무는 동의 여부와 관계없이 계속 진행됩니다. 이미 끝난 임시 로그인은 다시 필요할 수 있습니다. 설정은 계정 화면에서 언제든 바꿀 수 있습니다.')],
        actions:[{label:'보관하지 않기',grade:'secondary',onClick:m=>save(false,m)},{label:'동의하고 보관',grade:'primary',onClick:m=>save(true,m)}],
        onClose:()=>{modal=null;}
      });
    }
    show();
  }
  return { observe, clear };
}
