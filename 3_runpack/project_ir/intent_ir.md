# IntentIR —— 意图层（本次运行填写）

> 编译前端的产物。**先写 acceptance_criteria，再写方案**——给外行一个能判断的把手。

```yaml
IntentIR:
  intent:              <委托人想做什么，用他的话>
  domain:              <Cynefin 坐标：clear|complicated|complex|chaotic，可带分值如 complicated@0.6>
  objective_function:  <要最大化/最小化什么；如有：argmax EU(a|E,C) − λ·R(a) − μ·Cost(a)>
  hard_constraints:    [ <不可违反的约束> ]
  soft_constraints:    [ <偏好> ]
  stakeholders:        [ <谁会反应：竞争者/监管/对手方> ]
  acceptance_criteria: [ <"完成"的客观定义，外行可判断的目标/风险偏好/资源约束> ]
  capability_profile:  <外行 | 略懂 | 内行>   # 决定解释深度与审计严度
  mode:                <exploration | convergence>
  intensity:           <L0..L4，见分诊>
```
