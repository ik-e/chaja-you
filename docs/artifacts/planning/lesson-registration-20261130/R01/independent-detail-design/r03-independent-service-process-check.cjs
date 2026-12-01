// R01 synthetic processing guard model. Does not execute product, DB, browser, or external operations.
function check(c){
  if(c.kind==="access"){
    if(!c.ownerMatch||!c.accountMatch||!c.targetInScope||!c.workInScope||!c.effectInScope||!c.generationMatch||!c.permissionVerified||!c.sessionUsable||c.expired||c.revoked||!c.environmentMatch)return "BLOCK";
    if(c.sns&&(!c.consentExact||!c.snsAllowed||!c.isolationVerified||!c.snsActivated))return "HOLD";
    return "ALLOW_MODEL_ONLY";
  }
  if(c.kind==="proof"){
    if(!c.targetMatch||!c.goalMatch||!c.scopeMatch||!c.environmentMatch||!c.orderValid||!c.identityVerified||!c.independentVerified||!c.sourceQualified||!c.linkVerified||!c.effectMatch)return "NO_UPDATE";
    if(c.goalConfirm&&c.eventGoal&&!c.attemptLinked)return "NO_UPDATE";
    if(c.applied&&(!c.fieldObserved||!c.observationCurrent||!c.fieldValueVerified||!c.linkAtObservation))return "NO_UPDATE";
    return "QUALIFIED_MODEL_ONLY";
  }
  if(c.kind==="command"){
    if(c.existing==="expired")return "EXPIRED";
    if(c.existing&&c.sameDigest===false)return "CONFLICT";
    if(c.existing==="reserved")return "QUERY_EXISTING";
    if(c.existing==="committed"||c.existing==="rejected")return "REPLAY_EXISTING";
    return "NEW_COMMAND";
  }
  if(c.kind==="admission"){
    if(!c.active||c.deletionConflict||!c.explicitRequest||!c.identityVerified||!c.supportVerified||!c.permissionVerified||!c.scopeVerified)return "BLOCK";
    if(c.write&&(!c.approvalExact||!c.appliedValuesVerified||c.materialChanged))return "REPREPARE_OR_BLOCK";
    if(c.write&&c.needsInfo&&c.source!=="LATEST")return "REPREPARE_OR_BLOCK";
    return "ACCEPT_MODEL_ONLY";
  }
  if(c.kind==="dispatch"){
    if(!c.accepted||c.ended||!c.accessValid||!c.leaseValid||!c.fenceDurable||!c.permitUnused||!c.scopeMatch||!c.frozenInputMatch||!c.supportVerified)return "BLOCK";
    if(c.sameEffect==="UNKNOWN"||c.sameEffect==="CONFIRMED")return "BLOCK";
    if(c.priorEffectPossible&&(!c.noEffectProven||!c.noDelayedEffectProven||!c.newAcceptance))return "BLOCK";
    if(c.environment==="ACTUAL"&&!c.actualActivation)return "HOLD";
    return "DISPATCH_MODEL_ONLY";
  }
  if(c.kind==="delete"){
    if(c.rightsLost)return "BLOCK_ACCESS_NOW";
    if(!c.explicit||!c.impactKnown||!c.activeWorkSafe||!c.referencesProtected)return "PRE_ACCEPT_HOLD";
    if(!c.cleanupConfirmed)return "DELETING";
    return "DELETED_LOGICALLY";
  }
  if(c.kind==="recovery"){
    if(!c.enabled)return "SERVER_ONLY";
    if(!c.contextExact)return "SERVER_ONLY";
    if(c.ownSaveConfirmed&&c.sameSavedGeneration&&c.sameSavedContent&&c.newerLocal)return "KEEP_NEWER_LOCAL";
    if(c.ownSaveConfirmed&&c.sameSavedGeneration&&c.sameSavedContent)return "CLEAR_EXACT_LOCAL_ONLY";
    if(c.serverChanged&&c.localChanged)return "ASK_CONFLICT_ONLY";
    if(c.serverChanged)return "SERVER_ONLY";
    if(c.localChanged)return "RESTORE_EDIT_ONLY";
    return "SERVER_ONLY";
  }
  if(c.kind==="followup"){
    if(c.ended&&c.action==="write")return "BLOCK";
    if(c.ended&&c.oldVerdict==="UNKNOWN"&&c.action==="read"&&c.proofQualified)return "UPDATE_VERDICT_KEEP_ENDED";
    return "KEEP_STATE";
  }
  if(c.kind==="summary"){
    return c.goals.filter(g=>g.accepted&&g.ended).map(g=>g.verdict).join(",")||"NO_TERMINAL_ACCEPTED_GOALS";
  }
  return "UNKNOWN_CASE";
}
const cases = [
  {
    "id": "X01",
    "name": "정확 대상이 승인/접근 범위 밖",
    "input": {
      "kind": "access",
      "ownerMatch": true,
      "accountMatch": true,
      "targetInScope": false,
      "workInScope": true,
      "effectInScope": true,
      "generationMatch": true,
      "permissionVerified": true,
      "sessionUsable": true,
      "expired": false,
      "revoked": false,
      "environmentMatch": true,
      "sns": false
    },
    "expected": "BLOCK"
  },
  {
    "id": "X02",
    "name": "다른 대상을 가리키는 목표 근거",
    "input": {
      "kind": "proof",
      "targetMatch": false,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "X03",
    "name": "독립 검증 없는 사용자 보고로 APPLIED 변경",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": false,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "X04",
    "name": "MOCK 근거를 ACTUAL에서 사용",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": false,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "X05",
    "name": "관련 없는 SNS 동의",
    "input": {
      "kind": "access",
      "ownerMatch": true,
      "accountMatch": true,
      "targetInScope": true,
      "workInScope": true,
      "effectInScope": true,
      "generationMatch": true,
      "permissionVerified": true,
      "sessionUsable": true,
      "expired": false,
      "revoked": false,
      "environmentMatch": true,
      "sns": true,
      "consentExact": false,
      "snsAllowed": true,
      "isolationVerified": true,
      "snsActivated": true
    },
    "expected": "HOLD"
  },
  {
    "id": "X06",
    "name": "연결 이력이 없는 레슨에 독점 대상 관측 복사",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": false
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "P01",
    "name": "정확 범위와 계정·권한 일치",
    "input": {
      "kind": "access",
      "ownerMatch": true,
      "accountMatch": true,
      "targetInScope": true,
      "workInScope": true,
      "effectInScope": true,
      "generationMatch": true,
      "permissionVerified": true,
      "sessionUsable": true,
      "expired": false,
      "revoked": false,
      "environmentMatch": true,
      "sns": false
    },
    "expected": "ALLOW_MODEL_ONLY"
  },
  {
    "id": "P02",
    "name": "독립 검증한 사용자 제공 자료도 정확 증거로 허용",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "QUALIFIED_MODEL_ONLY"
  },
  {
    "id": "P03",
    "name": "과거 검증된 연결의 관측 이력 보전 (현재 연결로 승격하지 않음)",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": false,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "QUALIFIED_MODEL_ONLY"
  },
  {
    "id": "P04",
    "name": "늦은 관측이 최신 필드 덮어쓰기 금지",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": true,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": false,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "P05",
    "name": "이번 행위 증거 없는 접수 확인",
    "input": {
      "kind": "proof",
      "targetMatch": true,
      "goalMatch": true,
      "scopeMatch": true,
      "environmentMatch": true,
      "orderValid": true,
      "identityVerified": true,
      "independentVerified": true,
      "sourceQualified": true,
      "linkVerified": true,
      "effectMatch": true,
      "goalConfirm": true,
      "eventGoal": true,
      "attemptLinked": false,
      "applied": true,
      "fieldObserved": true,
      "observationCurrent": true,
      "fieldValueVerified": true,
      "linkAtObservation": true
    },
    "expected": "NO_UPDATE"
  },
  {
    "id": "P06",
    "name": "접근 세대 불일치",
    "input": {
      "kind": "access",
      "ownerMatch": true,
      "accountMatch": true,
      "targetInScope": true,
      "workInScope": true,
      "effectInScope": true,
      "generationMatch": false,
      "permissionVerified": true,
      "sessionUsable": true,
      "expired": false,
      "revoked": false,
      "environmentMatch": true,
      "sns": false
    },
    "expected": "BLOCK"
  },
  {
    "id": "P07",
    "name": "정확 SNS 승인 있어도 기능 미활성",
    "input": {
      "kind": "access",
      "ownerMatch": true,
      "accountMatch": true,
      "targetInScope": true,
      "workInScope": true,
      "effectInScope": true,
      "generationMatch": true,
      "permissionVerified": true,
      "sessionUsable": true,
      "expired": false,
      "revoked": false,
      "environmentMatch": true,
      "sns": true,
      "consentExact": true,
      "snsAllowed": true,
      "isolationVerified": true,
      "snsActivated": false
    },
    "expected": "HOLD"
  },
  {
    "id": "P08",
    "name": "동일 명령 동일 내용",
    "input": {
      "kind": "command",
      "existing": "committed",
      "sameDigest": true
    },
    "expected": "REPLAY_EXISTING"
  },
  {
    "id": "P09",
    "name": "같은 키 다른 내용",
    "input": {
      "kind": "command",
      "existing": "committed",
      "sameDigest": false
    },
    "expected": "CONFLICT"
  },
  {
    "id": "P10",
    "name": "예약 처리 불명",
    "input": {
      "kind": "command",
      "existing": "reserved",
      "sameDigest": true
    },
    "expected": "QUERY_EXISTING"
  },
  {
    "id": "P11",
    "name": "만료 명령",
    "input": {
      "kind": "command",
      "existing": "expired",
      "sameDigest": false
    },
    "expected": "EXPIRED"
  },
  {
    "id": "P12",
    "name": "정확 최신본 기준 변경 수락",
    "input": {
      "kind": "admission",
      "active": true,
      "deletionConflict": false,
      "explicitRequest": true,
      "identityVerified": true,
      "supportVerified": true,
      "permissionVerified": true,
      "scopeVerified": true,
      "write": true,
      "approvalExact": true,
      "appliedValuesVerified": true,
      "materialChanged": false,
      "needsInfo": true,
      "source": "LATEST"
    },
    "expected": "ACCEPT_MODEL_ONLY"
  },
  {
    "id": "P13",
    "name": "편집본 직접 외부 변경",
    "input": {
      "kind": "admission",
      "active": true,
      "deletionConflict": false,
      "explicitRequest": true,
      "identityVerified": true,
      "supportVerified": true,
      "permissionVerified": true,
      "scopeVerified": true,
      "write": true,
      "approvalExact": true,
      "appliedValuesVerified": true,
      "materialChanged": false,
      "needsInfo": true,
      "source": "DRAFT"
    },
    "expected": "REPREPARE_OR_BLOCK"
  },
  {
    "id": "P14",
    "name": "실질 변경 후 옛 승인",
    "input": {
      "kind": "admission",
      "active": true,
      "deletionConflict": false,
      "explicitRequest": true,
      "identityVerified": true,
      "supportVerified": true,
      "permissionVerified": true,
      "scopeVerified": true,
      "write": true,
      "approvalExact": true,
      "appliedValuesVerified": true,
      "materialChanged": true,
      "needsInfo": true,
      "source": "LATEST"
    },
    "expected": "REPREPARE_OR_BLOCK"
  },
  {
    "id": "P15",
    "name": "순수 조회는 최신본/변경 승인 불필요",
    "input": {
      "kind": "admission",
      "active": true,
      "deletionConflict": false,
      "explicitRequest": true,
      "identityVerified": true,
      "supportVerified": true,
      "permissionVerified": true,
      "scopeVerified": true,
      "write": false,
      "approvalExact": false,
      "appliedValuesVerified": false,
      "materialChanged": false,
      "needsInfo": true,
      "source": null
    },
    "expected": "ACCEPT_MODEL_ONLY"
  },
  {
    "id": "P16",
    "name": "삭제 충돌 중 신규 수락",
    "input": {
      "kind": "admission",
      "active": true,
      "deletionConflict": true,
      "explicitRequest": true,
      "identityVerified": true,
      "supportVerified": true,
      "permissionVerified": true,
      "scopeVerified": true,
      "write": true,
      "approvalExact": true,
      "appliedValuesVerified": true,
      "materialChanged": false,
      "needsInfo": true,
      "source": "LATEST"
    },
    "expected": "BLOCK"
  },
  {
    "id": "P17",
    "name": "모의 정확 최초 dispatch",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": true,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "NONE",
      "priorEffectPossible": false,
      "environment": "MOCK",
      "actualActivation": false
    },
    "expected": "DISPATCH_MODEL_ONLY"
  },
  {
    "id": "P18",
    "name": "같은 효과 불명",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": true,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "UNKNOWN",
      "priorEffectPossible": false,
      "environment": "MOCK",
      "actualActivation": false
    },
    "expected": "BLOCK"
  },
  {
    "id": "P19",
    "name": "확정된 동일 효과 재실행",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": true,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "CONFIRMED",
      "priorEffectPossible": false,
      "environment": "MOCK",
      "actualActivation": false
    },
    "expected": "BLOCK"
  },
  {
    "id": "P20",
    "name": "지연 효과 배제 없는 새로운 요청",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": true,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "NONE",
      "priorEffectPossible": true,
      "environment": "MOCK",
      "actualActivation": false,
      "noEffectProven": true,
      "noDelayedEffectProven": false,
      "newAcceptance": true
    },
    "expected": "BLOCK"
  },
  {
    "id": "P21",
    "name": "실제 외부 실행 HOLD",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": true,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "NONE",
      "priorEffectPossible": false,
      "environment": "ACTUAL",
      "actualActivation": false
    },
    "expected": "HOLD"
  },
  {
    "id": "P22",
    "name": "효과 전 durable fence 누락",
    "input": {
      "kind": "dispatch",
      "accepted": true,
      "ended": false,
      "accessValid": true,
      "leaseValid": true,
      "fenceDurable": false,
      "permitUnused": true,
      "scopeMatch": true,
      "frozenInputMatch": true,
      "supportVerified": true,
      "sameEffect": "NONE",
      "priorEffectPossible": false,
      "environment": "MOCK",
      "actualActivation": false
    },
    "expected": "BLOCK"
  },
  {
    "id": "P23",
    "name": "충돌 기존 업무 안전 종료 미확인",
    "input": {
      "kind": "delete",
      "rightsLost": false,
      "explicit": true,
      "impactKnown": true,
      "activeWorkSafe": false,
      "referencesProtected": true,
      "cleanupConfirmed": true
    },
    "expected": "PRE_ACCEPT_HOLD"
  },
  {
    "id": "P24",
    "name": "삭제 수락 후 정리 미확인",
    "input": {
      "kind": "delete",
      "rightsLost": false,
      "explicit": true,
      "impactKnown": true,
      "activeWorkSafe": true,
      "referencesProtected": true,
      "cleanupConfirmed": false
    },
    "expected": "DELETING"
  },
  {
    "id": "P25",
    "name": "실제 권한 상실 즉시 차단",
    "input": {
      "kind": "delete",
      "rightsLost": true,
      "explicit": true,
      "impactKnown": true,
      "activeWorkSafe": false,
      "referencesProtected": true,
      "cleanupConfirmed": true
    },
    "expected": "BLOCK_ACCESS_NOW"
  },
  {
    "id": "P26",
    "name": "로컬 복구 미활성",
    "input": {
      "kind": "recovery",
      "enabled": false,
      "contextExact": true,
      "localChanged": true
    },
    "expected": "SERVER_ONLY"
  },
  {
    "id": "P27",
    "name": "저장 확인 뒤 더 새로운 작성분 보호",
    "input": {
      "kind": "recovery",
      "enabled": true,
      "contextExact": true,
      "ownSaveConfirmed": true,
      "sameSavedGeneration": true,
      "sameSavedContent": true,
      "newerLocal": true
    },
    "expected": "KEEP_NEWER_LOCAL"
  },
  {
    "id": "P28",
    "name": "양쪽 변경 실제 충돌",
    "input": {
      "kind": "recovery",
      "enabled": true,
      "contextExact": true,
      "serverChanged": true,
      "localChanged": true
    },
    "expected": "ASK_CONFLICT_ONLY"
  },
  {
    "id": "P29",
    "name": "종료 불명 새 조회",
    "input": {
      "kind": "followup",
      "ended": true,
      "oldVerdict": "UNKNOWN",
      "action": "read",
      "proofQualified": true
    },
    "expected": "UPDATE_VERDICT_KEEP_ENDED"
  },
  {
    "id": "P30",
    "name": "종료 업무 재실행",
    "input": {
      "kind": "followup",
      "ended": true,
      "oldVerdict": "UNKNOWN",
      "action": "write",
      "proofQualified": true
    },
    "expected": "BLOCK"
  },
  {
    "id": "P31",
    "name": "종료 수락 목표만 집계",
    "input": {
      "kind": "summary",
      "goals": [
        {
          "accepted": false,
          "ended": true,
          "verdict": "FAILED"
        },
        {
          "accepted": true,
          "ended": false,
          "verdict": "UNKNOWN"
        },
        {
          "accepted": true,
          "ended": true,
          "verdict": "FAILED"
        },
        {
          "accepted": true,
          "ended": true,
          "verdict": "NOT_REACHED"
        }
      ]
    },
    "expected": "FAILED,NOT_REACHED"
  },
  {
    "id": "P32",
    "name": "순수 읽기 결과 불명은 기존 판정 보존",
    "input": {
      "kind": "followup",
      "ended": true,
      "oldVerdict": "UNKNOWN",
      "action": "read",
      "proofQualified": false
    },
    "expected": "KEEP_STATE"
  }
];
const results=cases.map(c=>({id:c.id,expected:c.expected,actual:check(c.input),pass:check(c.input)===c.expected}));
console.log(JSON.stringify({total:results.length,passed:results.filter(r=>r.pass).length,results},null,2));
if(results.some(r=>!r.pass)) process.exitCode=1;
