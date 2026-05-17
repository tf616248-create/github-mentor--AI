from langchain_core.messages import HumanMessage, SystemMessage
from backend import mentor_agent, SYSTEM_INSTRUCTIONS

def run_app():
    print("--- GitHub Mentor (Gemini Edition) Ready ---")
    
    messages = [SystemMessage(content=SYSTEM_INSTRUCTIONS)]

    while True:
        user_input = input("\nאת: ")
        
        if user_input.lower() in ["exit", "quit", "ביי"]:
            break

        messages.append(HumanMessage(content=user_input))

        try:
            result = mentor_agent.invoke({"messages": messages})
            
            assistant_message = result["messages"][-1]
            print(f"\nהסוכן: {assistant_message.content}")

            # שמירת ההיסטוריה לסיבוב הבא
            messages = result["messages"]

        except Exception as e:
            print(f"שגיאה: {e}")

if __name__ == "__main__":
    run_app()