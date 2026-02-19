import os, requests, asyncio
from typing_extensions import TypedDict
from colorama import Fore, Style, init
from openai import OpenAI
from agents import function_tool, SQLiteSession, Agent, Runner
from dotenv import load_dotenv

# Initialize colorama for colored terminal output
init(autoreset=True)

# Load environment variables from .env file
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

# Check if both API keys are loaded successfully
if not openai_api_key or not tavily_api_key:
    raise ValueError("OPENAI_API_KEY and TAVILY_API_KEY not found in environment variables.")

print(f""" 
 -----------------------------------
{Fore.GREEN}✅ Environment successfully loaded.{Style.RESET_ALL}
 -----------------------------------
""")

# Initialize OpenAI client and SQLite session for the agent
openai_client = OpenAI(api_key=openai_api_key)
sqlite_session = SQLiteSession("car_researcher")

# Define the structure of the parameters for the Tavily search tool using TypedDict
class TavilySearchParams(TypedDict):
    query: str         # The search query string
    max_results: int   # The maximum number of results to return

# Define the Tavily search function as a tool for the agent, which takes TavilySearchParams as input and returns a string summary of the search results
# This function makes a POST request to the Tavily API with the search query and processes the response to extract and summarize the results
# The summary is formatted as a numbered list of titles and content from the search results, and if there are no results, it returns a fallback message. 
# If the API request fails, it returns an error message with the status code. 
@function_tool
def tavily_search(params: TavilySearchParams) -> str:
    url = "https://api.tavily.com/search" 
    headers = {"Content-Type": "application/json"}  
    payload = {
        "api_key": tavily_api_key,  # Use the Tavily API key from environment
        "query": params["query"],   # The search query from params -- Agent will provide this when calling the tool
        "max_results": params.get("max_results", 2),  # Use max_results from params, default to 2 if not provided -- Agent can specify this when calling the tool
    }

    # Make the POST request to the Tavily API with the specified URL, payload, and headers. Set a timeout of 60 seconds to prevent hanging if the API is unresponsive.
    response = requests.post(url, json = payload, headers = headers, timeout=60) 

    if response.status_code == 200:  # If the request was successful
        results = response.json().get("results", [])  # Extract the 'results' list from the response JSON
        print(f"{Fore.GREEN} ✅ Tavily tool search successful. Processing results...{Style.RESET_ALL}")
        
        # Create a summary string by iterating over the results and formatting each result's title and content into a numbered list.
        summary = "\n".join([f"{i+1}. {r['title']}: {r['content']}" for i, r in enumerate(results)])
        return summary if summary else "No relevant results found."  # Return summary or fallback message
    else:
        return f"Tavily API error: {response.status_code}"  # Return error message with status code if request failed
    
# Define the agent with a name, instructions, model, and tools. 
# The instructions provide context and guidelines for how the agent should analyze user questions, determine when to use the Tavily search tool, and how to format its responses. 
# The agent is set to use the "gpt-4.1-mini" model and has access to the tavily_search tool defined above.
car_expert_agent = Agent(name = "Car Expert",
                             instructions = """
CONTEXT:
You are a world-class car expert with access to real-time web search via the tavily_search tool.

INSTRUCTION:
- Analyze the user's question and determine if recent or real-time information is needed.
- If the question involves recent events, news, or product info, always call tavily_search.
- Summarize search results clearly and concisely, do not copy-paste.
- Always start your answer with: "🔍 According to a web search …" when you used Tavily for the information
- Always start your answer with: "💡 Based on my knowledge …" when you did not use Tavily for the information

INPUT:
You will receive a conversation history and the latest user question. Use the full context to inform your response.

OUTPUT:
Provide a clear, well-structured answer that references the search results when appropriate. If you use tavily_search, integrate the findings into your summary.
When providing car information, use the following format:
- Car Model: [Model Name]
- Manufacturer: [Car Manufacturer]
- Car Type: [Sedan, SUV, etc.]
- Car Price: [On-Road Price if available]
- Fuel Type: [Petrol, Diesel, Electric, etc.]
- Key Features: [List of key features]
- Recent News: [Summary of recent news if applicable]
""",
    model = "gpt-5-mini",
    tools = [tavily_search]) # The agent can call the tavily_search tool when it determines that real-time information is needed to answer the user's question effectively.

# Define the main asynchronous function that will run the car researcher agent in a loop, allowing the user to ask questions and receive responses until they choose to exit.
async def main():
    try:
        print(f"{Fore.CYAN}Welcome to the Car Expert! Ask me anything about cars, and I'll provide you with the latest information using my web search capabilities.{Style.RESET_ALL}")
        while True:
            question = input(f"{Fore.CYAN}What would you like to know today? (or type 'exit'): {Style.RESET_ALL}")

            if question.lower() == "exit":
                print(f"{Fore.RED}Clearing session memory of the agent...{Style.RESET_ALL}")
                print(f"{Fore.RED}Exiting the Car Expert. Happy journey!{Style.RESET_ALL}")
                break

            # Validate user input before running the agent
            if not question:
                print(f"{Fore.RED}Please state a valid request or type 'exit' to quit.{Style.RESET_ALL}")
                continue

            print(f"{Fore.YELLOW} 🙋🏻‍♂️ User : {question}{Style.RESET_ALL}")

            # Run the agent with the user's question as input and the SQLite session for memory. 
            # The agent will process the question, determine if it needs to call the tavily_search tool, and generate a response based on its instructions and the search results if applicable.
            run = await Runner.run(
                starting_agent = car_expert_agent,
                input = question,
                session = sqlite_session,
            )

            print(f"\n{Fore.YELLOW}--- 🤖 AGENT'S RESPONSE ---{Style.RESET_ALL}\n")
            print(run.final_output)
            print(f"\n{Fore.YELLOW}--- 🤖 END OF AGENT'S RESPONSE ---{Style.RESET_ALL}\n")

    except Exception as e:
        print(f"{Fore.RED}❌ An error occurred: {e}{Style.RESET_ALL}")

# Run the main function asynchronously
if __name__ == "__main__":
    asyncio.run(main())