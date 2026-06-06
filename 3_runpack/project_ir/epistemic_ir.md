# EpistemicIR —— 认识层（本次运行填写）

> 主张与证据挂这里；承重★主张明细同步登记到 `../claims/claim_store.csv`、证据到 `../evidence/evidence_store.csv`。

```yaml
EpistemicIR:
  claims:
    - id:               <如 A>
      text:             <主张一句话>
      epistemic_status: <定理|模型最优|数据|检索|启发|判断|假设|推测>
      V_level:          <V0..V5>
      load_bearing:     <true=核心★ | false>
      weakest_dimension: <directness|freshness|independence|auditability|adversarial_exposure|action_relevance>
      lay_check_leaf:   <外行可查的那个叶子（可打开的来源/可重算/可问第三方）>
      falsifier:        <最便宜的证伪者>
  evidence:
    - id:           <如 E1>
      claim_id:     <支撑哪条>
      provenance:   <来源>
      source_root:  <原始根来源——两条引用同一 source_root 即同源，触发 T11>
      freshness:    <时效，过期触发 T7>
      independence: <是否独立于其它证据>
  assumptions:  [ <当作给定、标记待审> ]
  unknowns:
    - q:    <待解问题>
      VoI:  <信息价值：解决它会多大程度改变决策>
  contradictions: [ <强制找反证的结果> ]
```
