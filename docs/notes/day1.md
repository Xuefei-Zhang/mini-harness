#### [ ] Q1: 描述一个完整的 agent loop。从用户输入到最终输出，每一步发生了什么？

##### 什么是streaming， 抓取“pi --mode json -p "list files in current directory" 2>/dev/null | jq .” 的log看到

为什么这么多的message ，而且每次只有一句话，有些还是一个字一个字的更新，这就是相当于实际上，agent跟llm交互是单个token的更新，所以才有个stream 相关的模式？

#### [ ] Q3: 你的 agent loop 和 ReAct paper 中的描述有什么差异？为什么？

#### [ ] Q6: 描述 tool use 的完整流程：模型返回 tool_call → 解析 → 验证 → 执行 → 结果返回。每一步可能出错吗？怎么 recover？
