// R01 common semantic candidate synthetic checks, not product tests.
function canRetire(x){return !x.valid?"REJECT":!x.protected||x.unsafe?"HOLD":"DELETING";}

function mayUse(x){if(!x.owner||!x.permission)return false;if(x.mode==="stored")return x.retained;if(x.mode==="existing")return x.frozen&&x.safe;if(x.mode==="verify")return x.exact&&x.read&&x.safe&&x.support&&(!x.retired||!x.lesson)&&x.unresolved;return !x.retired&&!x.reserved;}

function result(v){if(!v.accepted)return null;if(!v.ended)return "UNDETERMINED";if(v.required.length&&v.required.every(x=>x==="confirmed"))return "CONFIRMED";if(v.required.includes("attempted_terminal_unmet"))return "FAILED";if(v.allNonreach&&!v.partial)return "NOT_REACHED";return "UNKNOWN";}

function afterEvidence(x){return {goal:x.goal==="UNKNOWN"&&x.exact&&x.complete?x.newGoal:x.goal,endedAt:x.endedAt,effect:x.exact&&x.qualified?x.newEffect:x.effect};}

function retentionClock(del,ends,open){if(del==null||ends.some(x=>x==null)||open.some(x=>x.resolved==null&&!(x.delivered&&x.at!=null)))return null;return Math.max(del,...ends,...open.map(x=>Math.min(x.resolved??Infinity,x.delivered&&x.at!=null?x.at:Infinity)));}

function draftConflict(x){if(x.receipt==="exact")return {type:"REPLAY"};if(x.receipt==="different")return {type:"KEY_CONFLICT"};if(!x.token||x.token.length>64)return {type:"INVALID_TOKEN"};if(x.stale)return {type:"BASIS_CONFLICT",has_open_draft:x.open,edit_id:x.open?x.edit:null};return {type:"VALID"};}

function applyFact(s,x){if(!x.active||!x.qualified||x.owner!==s.owner||!Object.hasOwn(s.targets,x.target)||s.targets[x.target].account!==x.account||s.targets[x.target].binding!==x.binding)return s;const t=s.targets[x.target],old=t.fields[x.field];if(old&&x.order<=old.order)return s;return {...s,targets:{...s.targets,[x.target]:{...t,fields:{...t.fields,[x.field]:{value:x.value,order:x.order}}}}};}
const fns={canRetire,mayUse,result,afterEvidence,retentionClock,draftConflict,applyFact};
const cases=[
  {
    "id": "S01",
    "fn": "canRetire",
    "args": [
      {
        "valid": true,
        "protected": true,
        "unsafe": false,
        "existing": 2
      }
    ],
    "expected": "DELETING"
  },
  {
    "id": "S02",
    "fn": "canRetire",
    "args": [
      {
        "valid": true,
        "protected": false
      }
    ],
    "expected": "HOLD"
  },
  {
    "id": "S03",
    "fn": "canRetire",
    "args": [
      {
        "valid": false,
        "protected": true
      }
    ],
    "expected": "REJECT"
  },
  {
    "id": "S04",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "stored"
      }
    ],
    "expected": true
  },
  {
    "id": "S05",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "ordinary"
      }
    ],
    "expected": false
  },
  {
    "id": "S06",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "existing"
      }
    ],
    "expected": true
  },
  {
    "id": "S07",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": false,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "existing"
      }
    ],
    "expected": false
  },
  {
    "id": "S08",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "verify"
      }
    ],
    "expected": true
  },
  {
    "id": "S09",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": true,
        "unresolved": true,
        "mode": "verify"
      }
    ],
    "expected": false
  },
  {
    "id": "S10",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": false,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "verify"
      }
    ],
    "expected": false
  },
  {
    "id": "S11",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": false,
        "lesson": false,
        "unresolved": true,
        "mode": "verify"
      }
    ],
    "expected": false
  },
  {
    "id": "S12",
    "fn": "mayUse",
    "args": [
      {
        "owner": false,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "stored"
      }
    ],
    "expected": false
  },
  {
    "id": "S13",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": false,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": true,
        "mode": "stored"
      }
    ],
    "expected": false
  },
  {
    "id": "S14",
    "fn": "mayUse",
    "args": [
      {
        "owner": true,
        "permission": true,
        "safe": true,
        "retired": true,
        "retained": true,
        "frozen": true,
        "exact": true,
        "read": true,
        "support": true,
        "lesson": false,
        "unresolved": false,
        "mode": "verify"
      }
    ],
    "expected": false
  },
  {
    "id": "G01",
    "fn": "result",
    "args": [
      {
        "accepted": false,
        "ended": true,
        "required": []
      }
    ],
    "expected": null
  },
  {
    "id": "G02",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": false,
        "required": []
      }
    ],
    "expected": "UNDETERMINED"
  },
  {
    "id": "G03",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": true,
        "required": [
          "confirmed",
          "confirmed"
        ]
      }
    ],
    "expected": "CONFIRMED"
  },
  {
    "id": "G04",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": true,
        "required": [
          "attempted_terminal_unmet",
          "unknown"
        ]
      }
    ],
    "expected": "FAILED"
  },
  {
    "id": "G05",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": true,
        "required": [
          "unknown"
        ],
        "allNonreach": false
      }
    ],
    "expected": "UNKNOWN"
  },
  {
    "id": "G06",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": true,
        "required": [
          "nonreach"
        ],
        "allNonreach": true,
        "partial": false
      }
    ],
    "expected": "NOT_REACHED"
  },
  {
    "id": "G07",
    "fn": "result",
    "args": [
      {
        "accepted": true,
        "ended": true,
        "required": [
          "nonreach",
          "confirmed"
        ],
        "allNonreach": true,
        "partial": true
      }
    ],
    "expected": "UNKNOWN"
  },
  {
    "id": "G08",
    "fn": "afterEvidence",
    "args": [
      {
        "goal": "FAILED",
        "effect": "UNKNOWN",
        "newGoal": "CONFIRMED",
        "newEffect": "CONFIRMED",
        "endedAt": 12,
        "exact": true,
        "complete": true,
        "qualified": true
      }
    ],
    "expected": {
      "goal": "FAILED",
      "endedAt": 12,
      "effect": "CONFIRMED"
    }
  },
  {
    "id": "G09",
    "fn": "afterEvidence",
    "args": [
      {
        "goal": "UNKNOWN",
        "effect": "UNKNOWN",
        "newGoal": "CONFIRMED",
        "newEffect": "CONFIRMED",
        "endedAt": 12,
        "exact": true,
        "complete": true,
        "qualified": true
      }
    ],
    "expected": {
      "goal": "CONFIRMED",
      "endedAt": 12,
      "effect": "CONFIRMED"
    }
  },
  {
    "id": "G10",
    "fn": "afterEvidence",
    "args": [
      {
        "goal": "UNKNOWN",
        "effect": "UNKNOWN",
        "newGoal": "CONFIRMED",
        "newEffect": "CONFIRMED",
        "endedAt": 12,
        "exact": false,
        "complete": true,
        "qualified": true
      }
    ],
    "expected": {
      "goal": "UNKNOWN",
      "endedAt": 12,
      "effect": "UNKNOWN"
    }
  },
  {
    "id": "R01",
    "fn": "retentionClock",
    "args": [
      10,
      [],
      []
    ],
    "expected": 10
  },
  {
    "id": "R02",
    "fn": "retentionClock",
    "args": [
      10,
      [
        5
      ],
      []
    ],
    "expected": 10
  },
  {
    "id": "R03",
    "fn": "retentionClock",
    "args": [
      10,
      [
        12,
        13
      ],
      [
        {
          "resolved": 15
        },
        {
          "delivered": true,
          "at": 17
        }
      ]
    ],
    "expected": 17
  },
  {
    "id": "R04",
    "fn": "retentionClock",
    "args": [
      10,
      [
        12
      ],
      [
        {
          "delivered": false,
          "at": 17
        }
      ]
    ],
    "expected": null
  },
  {
    "id": "R05",
    "fn": "retentionClock",
    "args": [
      10,
      [
        null
      ],
      []
    ],
    "expected": null
  },
  {
    "id": "R06",
    "fn": "retentionClock",
    "args": [
      10,
      [
        20
      ],
      [
        {
          "delivered": true,
          "at": 14
        }
      ]
    ],
    "expected": 20
  },
  {
    "id": "R07",
    "fn": "retentionClock",
    "args": [
      10,
      [
        15
      ],
      [
        {
          "resolved": 18,
          "delivered": true,
          "at": 17
        },
        {
          "delivered": false,
          "at": 18
        }
      ]
    ],
    "expected": null
  },
  {
    "id": "R08",
    "fn": "retentionClock",
    "args": [
      10,
      [
        15
      ],
      [
        {
          "resolved": 18,
          "delivered": true,
          "at": 17
        }
      ]
    ],
    "expected": 17
  },
  {
    "id": "D01",
    "fn": "draftConflict",
    "args": [
      {
        "token": "x",
        "stale": true,
        "open": false
      }
    ],
    "expected": {
      "type": "BASIS_CONFLICT",
      "has_open_draft": false,
      "edit_id": null
    }
  },
  {
    "id": "D02",
    "fn": "draftConflict",
    "args": [
      {
        "token": "x",
        "stale": true,
        "open": true,
        "edit": "E"
      }
    ],
    "expected": {
      "type": "BASIS_CONFLICT",
      "has_open_draft": true,
      "edit_id": "E"
    }
  },
  {
    "id": "D03",
    "fn": "draftConflict",
    "args": [
      {
        "token": null
      }
    ],
    "expected": {
      "type": "INVALID_TOKEN"
    }
  },
  {
    "id": "D04",
    "fn": "draftConflict",
    "args": [
      {
        "token": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    ],
    "expected": {
      "type": "INVALID_TOKEN"
    }
  },
  {
    "id": "D05",
    "fn": "draftConflict",
    "args": [
      {
        "token": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    ],
    "expected": {
      "type": "VALID"
    }
  },
  {
    "id": "D06",
    "fn": "draftConflict",
    "args": [
      {
        "receipt": "exact",
        "token": "x",
        "stale": true,
        "open": false
      }
    ],
    "expected": {
      "type": "REPLAY"
    }
  },
  {
    "id": "D07",
    "fn": "draftConflict",
    "args": [
      {
        "receipt": "different",
        "token": "x"
      }
    ],
    "expected": {
      "type": "KEY_CONFLICT"
    }
  },
  {
    "id": "A01",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": true,
        "qualified": true,
        "owner": "O",
        "target": "A",
        "account": "EA",
        "binding": "BA",
        "field": "submission",
        "value": "submitted",
        "order": 2
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            },
            "submission": {
              "value": "submitted",
              "order": 2
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  },
  {
    "id": "A02",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": true,
        "qualified": true,
        "owner": "O",
        "target": "B",
        "account": "EA",
        "binding": "BA",
        "field": "submission",
        "value": "submitted",
        "order": 2
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  },
  {
    "id": "A03",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": true,
        "qualified": true,
        "owner": "O",
        "target": "A",
        "account": "OTHER",
        "binding": "BA",
        "field": "submission",
        "value": "submitted",
        "order": 2
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  },
  {
    "id": "A04",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": false,
        "qualified": true,
        "owner": "O",
        "target": "A",
        "account": "EA",
        "binding": "BA",
        "field": "submission",
        "value": "submitted",
        "order": 2
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  },
  {
    "id": "A05",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": true,
        "qualified": false,
        "owner": "O",
        "target": "A",
        "account": "EA",
        "binding": "BA",
        "field": "submission",
        "value": "submitted",
        "order": 2
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  },
  {
    "id": "A06",
    "fn": "applyFact",
    "args": [
      {
        "owner": "O",
        "targets": {
          "A": {
            "account": "EA",
            "binding": "BA",
            "fields": {
              "price": {
                "value": 240000,
                "order": 1
              }
            }
          },
          "B": {
            "account": "EA",
            "binding": "BB",
            "fields": {
              "price": {
                "value": 280000,
                "order": 1
              }
            }
          }
        }
      },
      {
        "active": true,
        "qualified": true,
        "owner": "O",
        "target": "A",
        "account": "EA",
        "binding": "BA",
        "field": "price",
        "value": 200000,
        "order": 1
      }
    ],
    "expected": {
      "owner": "O",
      "targets": {
        "A": {
          "account": "EA",
          "binding": "BA",
          "fields": {
            "price": {
              "value": 240000,
              "order": 1
            }
          }
        },
        "B": {
          "account": "EA",
          "binding": "BB",
          "fields": {
            "price": {
              "value": 280000,
              "order": 1
            }
          }
        }
      }
    }
  }
];
const results=cases.map(x=>({...x,actual:fns[x.fn](...x.args),pass:JSON.stringify(fns[x.fn](...x.args))===JSON.stringify(x.expected)}));
console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));if(results.some(x=>!x.pass))process.exitCode=1;
