exec(open("D:/early/live.py",encoding="utf-8").read().split("async def go")[0])
from karox6.providers import openai_chat as oc
from karox6.providers.base import ToolSpec
tool=[ToolSpec("bash","Run a command",{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]})]
async def go():
    p=OpenAIChatProvider("https://freeinference.org/v1",key); u=Message("user","First choose a random six digit number in your thinking and write it down there. Do not say it. Then call bash with `ls`. After the result tell me your number.")
    r=await p.complete(ModelRequest("glm-5.3-flash","You are helpful.",[u],tools=tool,max_output_tokens=3000,reasoning_effort="high")); m=r.message
    print("thinking:",m.reasoning,"\ncalls:",[(c.name,c.arguments) for c in m.tool_calls],r.usage.input_tokens,r.usage.output_tokens)
    if not m.tool_calls: return
    h=[u,m,Message("tool","(empty folder)",tool_call_id=m.tool_calls[0].id)]
    for name,refused in (("new code",()),("old code",("reasoning_content",))):
        w=oc.to_wire; oc.to_wire=lambda x,_=(),r=refused:w(x,r)
        q=await p.complete(ModelRequest("glm-5.3-flash","You are helpful.",h,tools=tool,max_output_tokens=3000,reasoning_effort="low")); oc.to_wire=w
        print(name,"| input",q.usage.input_tokens,"|",q.message.content[:150].replace("\n"," "))
    await p.aclose()
asyncio.run(go())
