from langchain_ollama import ChatOllama
from tools import get_weather,currency_conversion
from langchain_core.messages import HumanMessage, ToolMessage
from currency_not_found_exception import CurrencyNotFoundError
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

# llm = ChatGroq(
#     model=MODEL,
#     groq_api_key=API_KEY,
#     temperature=0.0,
#     max_tokens=500,
# )

llm = ChatOllama(model="llama3.2")



tools=[get_weather,currency_conversion]

llm_with_tools=llm.bind_tools(tools)

if __name__=="__main__":



    questions=["is it a nice weather to go outside in algiers today?","what is 50 euros in algerian dinars?","who are you?"]
    for question in questions:
        fallback=False
        messages = [HumanMessage(question)]
        # call the llm binded with tools and add the reponse to the list of messages
        response = llm_with_tools.invoke(messages)
        messages.append(response)

        for tool_call in response.tool_calls:
            # call the tool and add its response as a ToolMessage in the list of messages
            selected_tool = {"get_weather": get_weather, "currency_conversion": currency_conversion}[tool_call["name"]]
            try:
                tool_result = selected_tool.invoke(tool_call["args"])
                messages.append(ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"]))
            except (CurrencyNotFoundError,RuntimeError) as e:
                # if an error occurs in the tool execution, let the raw llm answer the question itself
                print("Route: FALLBACK")
                print (f"fallback due to {e}:")
                fallback=True
                fallback_response=llm.invoke(question)
                print("User: "+question)
                print("Agent: "+fallback_response.content)
                print("\n \n")

        # if response doesnt have tool_calls attribute
        if not response.tool_calls:
            print("Route: DIRECT")
            direct_response=llm.invoke(question)
            print("User: "+question)
            print("Agent: "+direct_response.content)
            print("\n \n")
        elif fallback:
            pass  # already handled
        else:
            # if tools has been used take all their inputs and call lllm again
            print("Route: TOOL")
            final_response = llm.invoke(messages)
            print("User: "+question)
            print ("tool call: "+ tool_call["name"])
            print("Agent: "+final_response.content)
            print("\n \n")
