// Selected synthetic semantic checks only; not product, SQL, HTTP, browser or platform tests.
function rollup(v){if(!v.accepted)return null;if(!v.ended)return "UNDETERMINED";if(v.mode==="READ"){return v.read==="qualified"?"CONFIRMED":v.read==="terminal_failed"?"FAILED":v.read==="proven_nonreach"?"NOT_REACHED":"UNKNOWN";}const e=v.effects??[],r=e.filter(x=>x.required);if(r.length&&r.every(x=>x.attempt==="ATTEMPTED"&&x.proof==="CONFIRMED"))return "CONFIRMED";if(r.some(x=>x.attempt==="ATTEMPTED"&&x.proof==="TERMINAL_UNMET"))return "FAILED";if(e.length&&e.every(x=>x.attempt==="NOT_ATTEMPTED"&&x.proof==="NONREACH"))return "NOT_REACHED";return "UNKNOWN";}

function clock(deleteAt,goals){if(deleteAt==null||goals.some(g=>g.ended==null||(g.openUnknown&&g.resolved==null&&g.guided==null)))return null;return Math.max(deleteAt,...goals.map(g=>Math.max(g.ended,g.openUnknown?Math.min(g.resolved??Infinity,g.guided??Infinity):g.resolved??0)));}

function purge(start,now,protect){return start!=null&&now>=start+30&&!protect.refs&&!protect.unresolved&&!protect.replay&&!protect.legal&&!protect.backup&&!protect.cleanup;}

function retirement(v){if(!v.owner||!v.approved||!v.current)return "REJECT";if(!v.refsProtected||v.overlapUnsafe)return "HOLD";return "DELETING";}

function saveOutcome(v){if(v.receipt==="EXACT")return "REPLAY";if(v.receipt==="DIFFERENT")return "CONFLICT";if(v.receipt==="PENDING")return "WAIT_RESULT";if(!v.active||v.generation!==v.expected)return "CONFLICT";return v.sameValueAndBasis?"NO_CHANGE":"WRITE";}

function updateFact(v){if(!v.qualified||!v.exactTarget||!v.active||v.newOrder<=v.oldOrder)return v.old;return {...v.old,[v.key]:v.value};}

function canWrite(v){return v.match&&v.permission==="GRANTED"&&!v.blocked&&v.currentGeneration&&v.approved&&!v.unresolved;}
const funcs={rollup,clock,purge,retirement,saveOutcome,updateFact,canWrite};
const cases=[
  [
    "R01",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          },
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          }
        ]
      }
    ],
    "CONFIRMED"
  ],
  [
    "R02",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          },
          {
            "required": true,
            "attempt": "UNKNOWN",
            "proof": "UNKNOWN"
          }
        ]
      }
    ],
    "UNKNOWN"
  ],
  [
    "R03",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "TERMINAL_UNMET"
          },
          {
            "required": true,
            "attempt": "UNKNOWN",
            "proof": "UNKNOWN"
          }
        ]
      }
    ],
    "FAILED"
  ],
  [
    "R04",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "NOT_ATTEMPTED",
            "proof": "NONREACH"
          },
          {
            "required": true,
            "attempt": "NOT_ATTEMPTED",
            "proof": "NONREACH"
          }
        ]
      }
    ],
    "NOT_REACHED"
  ],
  [
    "R05",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          },
          {
            "required": true,
            "attempt": "NOT_ATTEMPTED",
            "proof": "NONREACH"
          }
        ]
      }
    ],
    "UNKNOWN"
  ],
  [
    "R06",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "UNKNOWN",
            "proof": "UNKNOWN"
          },
          {
            "required": true,
            "attempt": "NOT_ATTEMPTED",
            "proof": "NONREACH"
          }
        ]
      }
    ],
    "UNKNOWN"
  ],
  [
    "R07",
    "rollup",
    [
      {
        "accepted": false,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          }
        ]
      }
    ],
    null
  ],
  [
    "R08",
    "rollup",
    [
      {
        "accepted": true,
        "ended": false,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          }
        ]
      }
    ],
    "UNDETERMINED"
  ],
  [
    "R09",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": []
      }
    ],
    "UNKNOWN"
  ],
  [
    "R10",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [],
        "mode": "READ",
        "read": "returned_only"
      }
    ],
    "UNKNOWN"
  ],
  [
    "R11",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [],
        "mode": "READ",
        "read": "qualified"
      }
    ],
    "CONFIRMED"
  ],
  [
    "R12",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "NOT_ATTEMPTED",
            "proof": "NONREACH"
          },
          {
            "required": false,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          }
        ]
      }
    ],
    "UNKNOWN"
  ],
  [
    "R13",
    "rollup",
    [
      {
        "accepted": true,
        "ended": true,
        "effects": [
          {
            "required": true,
            "attempt": "ATTEMPTED",
            "proof": "CONFIRMED"
          },
          {
            "required": false,
            "attempt": "ATTEMPTED",
            "proof": "TERMINAL_UNMET"
          }
        ]
      }
    ],
    "CONFIRMED"
  ],
  [
    "D01",
    "clock",
    [
      10,
      []
    ],
    10
  ],
  [
    "D02",
    "clock",
    [
      10,
      [
        {
          "ended": 5
        }
      ]
    ],
    10
  ],
  [
    "D03",
    "clock",
    [
      10,
      [
        {
          "ended": 12
        },
        {
          "ended": 11
        }
      ]
    ],
    12
  ],
  [
    "D04",
    "clock",
    [
      10,
      [
        {
          "ended": 12,
          "openUnknown": true
        }
      ]
    ],
    null
  ],
  [
    "D05",
    "clock",
    [
      10,
      [
        {
          "ended": 12,
          "openUnknown": true,
          "guided": 15
        },
        {
          "ended": 13,
          "openUnknown": true,
          "resolved": 17
        }
      ]
    ],
    17
  ],
  [
    "D06",
    "clock",
    [
      10,
      [
        {
          "ended": null
        }
      ]
    ],
    null
  ],
  [
    "D07",
    "clock",
    [
      10,
      [
        {
          "ended": 20,
          "openUnknown": true,
          "guided": 15
        }
      ]
    ],
    20
  ],
  [
    "D08",
    "purge",
    [
      10,
      39,
      {}
    ],
    false
  ],
  [
    "D09",
    "purge",
    [
      10,
      40,
      {}
    ],
    true
  ],
  [
    "D10",
    "purge",
    [
      10,
      41,
      {
        "unresolved": true
      }
    ],
    false
  ],
  [
    "D11",
    "purge",
    [
      10,
      41,
      {
        "refs": true
      }
    ],
    false
  ],
  [
    "D12",
    "purge",
    [
      10,
      41,
      {
        "legal": true
      }
    ],
    false
  ],
  [
    "D13",
    "purge",
    [
      10,
      41,
      {
        "replay": true
      }
    ],
    false
  ],
  [
    "D14",
    "retirement",
    [
      {
        "owner": true,
        "approved": true,
        "current": true,
        "refsProtected": true,
        "overlapUnsafe": false,
        "activeWorks": 3
      }
    ],
    "DELETING"
  ],
  [
    "D15",
    "retirement",
    [
      {
        "owner": true,
        "approved": true,
        "current": false,
        "refsProtected": true,
        "overlapUnsafe": false
      }
    ],
    "REJECT"
  ],
  [
    "D16",
    "retirement",
    [
      {
        "owner": true,
        "approved": true,
        "current": true,
        "refsProtected": false,
        "overlapUnsafe": false
      }
    ],
    "HOLD"
  ],
  [
    "S01",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 3,
        "expected": 2,
        "sameValueAndBasis": false,
        "receipt": "EXACT"
      }
    ],
    "REPLAY"
  ],
  [
    "S02",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 3,
        "expected": 2,
        "sameValueAndBasis": true
      }
    ],
    "CONFLICT"
  ],
  [
    "S03",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 2,
        "expected": 2,
        "sameValueAndBasis": true
      }
    ],
    "NO_CHANGE"
  ],
  [
    "S04",
    "saveOutcome",
    [
      {
        "active": false,
        "generation": 2,
        "expected": 2,
        "sameValueAndBasis": false
      }
    ],
    "CONFLICT"
  ],
  [
    "S05",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 2,
        "expected": 2,
        "sameValueAndBasis": false,
        "receipt": "DIFFERENT"
      }
    ],
    "CONFLICT"
  ],
  [
    "S06",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 2,
        "expected": 2,
        "sameValueAndBasis": false
      }
    ],
    "WRITE"
  ],
  [
    "S07",
    "saveOutcome",
    [
      {
        "active": true,
        "generation": 2,
        "expected": 2,
        "sameValueAndBasis": false,
        "receipt": "PENDING"
      }
    ],
    "WAIT_RESULT"
  ],
  [
    "A01",
    "updateFact",
    [
      {
        "qualified": true,
        "exactTarget": true,
        "active": true,
        "oldOrder": 1,
        "newOrder": 2,
        "old": {
          "price": 240000,
          "status": "draft"
        },
        "key": "status",
        "value": "submitted"
      }
    ],
    {
      "price": 240000,
      "status": "submitted"
    }
  ],
  [
    "A02",
    "updateFact",
    [
      {
        "qualified": true,
        "exactTarget": true,
        "active": true,
        "oldOrder": 1,
        "newOrder": 1,
        "old": {
          "price": 240000,
          "status": "draft"
        },
        "key": "status",
        "value": "submitted"
      }
    ],
    {
      "price": 240000,
      "status": "draft"
    }
  ],
  [
    "A03",
    "updateFact",
    [
      {
        "qualified": true,
        "exactTarget": false,
        "active": true,
        "oldOrder": 1,
        "newOrder": 2,
        "old": {
          "price": 240000,
          "status": "draft"
        },
        "key": "status",
        "value": "submitted"
      }
    ],
    {
      "price": 240000,
      "status": "draft"
    }
  ],
  [
    "A04",
    "updateFact",
    [
      {
        "qualified": true,
        "exactTarget": true,
        "active": false,
        "oldOrder": 1,
        "newOrder": 2,
        "old": {
          "price": 240000,
          "status": "draft"
        },
        "key": "status",
        "value": "submitted"
      }
    ],
    {
      "price": 240000,
      "status": "draft"
    }
  ],
  [
    "A05",
    "updateFact",
    [
      {
        "qualified": false,
        "exactTarget": true,
        "active": true,
        "oldOrder": 1,
        "newOrder": 2,
        "old": {
          "price": 240000,
          "status": "draft"
        },
        "key": "status",
        "value": "submitted"
      }
    ],
    {
      "price": 240000,
      "status": "draft"
    }
  ],
  [
    "X01",
    "canWrite",
    [
      {
        "match": true,
        "permission": "GRANTED",
        "blocked": false,
        "currentGeneration": true,
        "approved": true,
        "unresolved": false
      }
    ],
    true
  ],
  [
    "X02",
    "canWrite",
    [
      {
        "match": true,
        "permission": "UNVERIFIED",
        "blocked": false,
        "currentGeneration": true,
        "approved": true,
        "unresolved": false
      }
    ],
    false
  ],
  [
    "X03",
    "canWrite",
    [
      {
        "match": true,
        "permission": "GRANTED",
        "blocked": true,
        "currentGeneration": true,
        "approved": true,
        "unresolved": false
      }
    ],
    false
  ],
  [
    "X04",
    "canWrite",
    [
      {
        "match": true,
        "permission": "GRANTED",
        "blocked": false,
        "currentGeneration": true,
        "approved": true,
        "unresolved": true
      }
    ],
    false
  ],
  [
    "X05",
    "canWrite",
    [
      {
        "match": true,
        "permission": "GRANTED",
        "blocked": false,
        "currentGeneration": false,
        "approved": true,
        "unresolved": false
      }
    ],
    false
  ]
];
const results=cases.map(([id,fn,args,expected])=>{const actual=funcs[fn](...args);return {id,fn,expected,actual,pass:JSON.stringify(actual)===JSON.stringify(expected)}});
console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));
if(results.some(x=>!x.pass))process.exitCode=1;
