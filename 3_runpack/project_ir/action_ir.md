# ActionIR —— 行动层（本次运行填写）

```yaml
ActionIR:
  candidate_actions:
    - id:   <如 a1>
      desc: <候选行动>
      pros: [ ... ]
      cons: [ ... ]
  decision_rule:   <argmax EU − λR − μCost ；高不确定下：minimax regret>
  recommended:     <选中的候选 + 理由 + 押注反对的那个活备选>
  reality_contracts: [ <RC#1, RC#2 …，明细见 ../contracts/reality_contracts.md> ]
  reversibility:   <可逆 | 部分可逆 | 不可逆>
  rollback:        <撤销/回滚/kill 机制——不可逆行动无此项则违反 T12>
```
