# This is my Learning Notes.

### Virtual Environment
#### A Virtual Environment (venv) is an isolated space for a Python project where you can install its own packages without affecting other projects.

### To create a venv
In your project folder, run:
py -3.14 -m venv .venv
### To activate it on Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

### OpenAI API Standard
#### We use the OpenAI Python SDK to make API calls to our local Ollama model. Ollama supports the OpenAI-compatible API format, allowing us to use the same SDK and API-call structure with different compatible models and providers.

### Role
#### Role helps to identify the speaker 
| Role | Identity|
|:------:|:----:|
| user  |we the  users|
|assistant|  the model own replies|
|system |Hidden instructions that set the AI model's behaviour|
<hr>

#### Conversation Loop
To make the chat feel like a conversation, add a Loop. Chat Loop.
<hr>

### Give LLM Context.
**LLM's are Stateless** - They don't have memory.

#### Then how do they remember our earlier conversations?
 Every API Call is a brand new for the LLM once the call ends, it's over. Then how it remembers earlier messages?

 <u>*<b>Every time you send a Query, internally along with it your entire conversation history(your query and model replies) also gets appended, and sometimes system instructions also and that becomes the full "Prompt"/"Context"</b></u>

**Prompt = Query + History + System instructions => "Conext" for the LLM**

There is a limit on the context it can read = 

**Context Window (Measured in tokens)**

Sometimes when the conversation becomes too long, it may loose some context because of the context window limit, so to tackle this models use these techniques
- Skip some chats
- Summarize the history and append (compact)
- Fetch context from external DB - Vector DB, when needed (RAG)
<hr>

#### Give LLM A Persona
To set **models Behaviour** we can **give prompt as  system (role:system)**. System instructions should be top level before any other messages.
<hr>

#### Make LLM Use Tools.
It is a feature of LLM APIs where <u>**we
describe our functions(tools) to the model**</u>, and the <u>**model**</u> instead of  answering, can <u>**reply with a request to call one of those fns with specific arguments.
Our code then runs the fn and gives the output of the fn call as request back to the model and the model gives the final output**.</u>

**LLM Does not run the fn. It only says which fn it wants the code to run**.

<u>**LLM gets to know about our tools(fns) because we send it along the query**</u>.

Tools = [{Tool1},{Tool2},...]

**Two API calls for one user query**

1. To get which tool to use.
2. To get final response after tool call finishes.

**Model Itself decides if tool call is needed, and which tool is needed**
(This is the Intelligent part where LLM is helping us with)

We can define the tools in a seperate file.

<u>**Model cannot see our code**</u><br>
We need to send details of our fn(tool) to the model

**Flow**
1. First we send messages + Tools.
2.  Fetch the message from response.
3. if message has tool_calls not None, then we need to make a tool call.
4. Append the msg to history
5. Go through the tool_calls list
6. Get each tool name and arguments
7. Convert arguments(JSON String '{}') to dictionary
8. Call the actual fn with the arguments
unpacked using ** operator.<br>
   **result = fn(args)**
9. Append the result to the message history with role:"tool"
10. Call the LLM again.
<hr>

#### Parallel Vs Sequential Tool Calling.
Parallel Tool calling - Calling multiple tools at a time.<br>

Sequential Tool Calling(**<u>Chained Tool</u>** calling) - When one tool call depends on the result of the other. Execute one tool call at a time.

### Agentic Loop
Add a loop to call tools as long as the model requests.
Before adding agentic loop - Chained tool call, our agent can only do parallel tool calling.

But if oone tool call depends on the result of the other, we have not added that capability.

So what happens is -:
1. Agent tells to call one tool and waits for its result.
2. Once it gets the result, it tells to make another call,but as there is no loop and we are only checking if the agent requests for tool call in 1st call, the dependant tool calls are not made and we get an empty response as the agent has not completed the process, but we are printing the response.
3. We print response, the response is " ".

So we need a loop to call tools as long as the model requests.
This loop is Called - **<u>Agentic Loop</u>**.

### Exception Handling
What if a tool call fails? it might affect the other tool calls and program may crash.
So we need to acknowledge this and catch the error and append the error to message history as role : tool.

That is why we put the tool call logic in
Try-Except block, to catch the exceptions.

Chained tool calling can run indefinetly - if the model keeps asking for tool calls, it will run forever.

To Handle it, we can add a limit on the loop - a limited for loop. So if the limit exceeds we can stop the loop and give response to user with a fallback message saying that the model can't complete the response within the step limit.

#### Other Limitations
- If a Tool call returns wrong result, then the tools dependant on its result may carry the wrong result and the final output also will be wrong.

- Small models may not be that intelligent , so the order of tool call in chained tool calling may not be the best order. This is a model-level limitation.
Small models struggle with multi-step planning.

- **Prompt Injection** - Let's say we have a tool which searches web.
And say it searches a website which has malicious code in it and it returns the result and that malicious result gets passed to LLM and then it takes its action. This is a security limitation.
<hr>

#### ANSI Escape codes.
special sequences of characters embedded in text that control terminal display features like text colors, font styles (such as bold or underline), and cursor movement

Working:
1. An ANSI escape sequence starts with an Escape character (ESC), represented as \033 or \x1b.
2. It is followed by [ (Control Sequence Introducer).
3. Parameters specify the action to perform.
4. The final character determines the operation.

Example:

print("\033[31mHello World\033[0m")

- \033 – Escape character.
- [ – Begins the control sequence.
- 31m – Changes text color to red.
- \033[0m – Resets text formatting to default.
- 0 – Parameter that resets all text formatting to default.
- m – Final character indicating a text formatting (SGR) command.The letter m indicates the end of the ANSI formatting command and tells the terminal to apply the specified formatting.

#### Common ANSI Escape Codes:
Code	Function : 
- \033[31m	Red text
- \033[32m	Green text
- \033[33m	Yellow text
- \033[34m	Blue text
- \033[1m	Bold text
- \033[90m - Grey text

Applications:
- Displaying colored text in terminals.
- Highlighting important messages.
- Creating command-line interfaces.
- Controlling cursor position.
- Clearing and updating terminal screens

In short: ANSI escape codes allow programs to control the appearance and behavior of terminal output using special character sequences.
<hr>

### Add Streaming to Agent.
Make the response appear as word by word(token by token)

**Streaming** -> Real time continuous generation and flow of data from diverse sources, captured and processed as it arrives rather than stored in large batches(Data arrives as segments(small pieces)).

To make our agent stream response, in the agent call add stream = True.<br>
Right now we print the response after all the segments are recieved, that is why it feels like the response is taking time.
Right now, our program waits for complete response, then prints it.

Wait 10 sec to see full response X.<br>
First Word appears in 1-2 seconds - Yes.

Streaming does not make the model faster , total time taken to respond is still the same, what improves is the <u>*Time to see the first word*</u>

**TTFT(Time to First Token)** -

TTFT is the duration between sending a prompt to a LLM and recieving the first piece of output.It measures how quickly an AI system transitions from Idle to Active,
**Directly shaping the users <u>perception of speed and responsiveness**</u>.

Once streaming is on, we need to process the chunks accordingly.

**Stream Processing**.
<hr>

### RAG - Retrieval Augmented Generation.
Why Rag?<br>
LLMs has a pre-training cut of date, it only knows the things it has trained on till that date. That is why we are giving it access to tools like web search etc so that it can get the info it want ,if it does not know it.

But websearch searches  the internet , what about your personal files, company specific documents & policies etc?. These are sensitive files , you dont want to upload it on internet or train an LLM with it, which would be costly and time consuming.

Then how will the LLM answer your query related to the content in these files?

What you can do is, <u> put all these sensitive files in an **external knowledge base (A Vector DB)** </u>,and then enable the LLM to retrieve relevant information from this database through a controlled retrieval mechanism whenever needed.

<u> **Why Vector DB?** - Because in Vector DB, we can do semantic search, as it stores data as vectors(embeddings).</u>

**Semantic Search** - Meaning based search. not necessarily exact match.

So RAG follows - 

1. Retrieve - Query the Vector DB and fectch info when needed.
2. Augment -  Append the result to the original query, this becomes the context for the LLM.
3. Generate - Generate the final response.
<br>

To create embeddings(vectors) , we can  use
an embedding model, which generates embedding from text, images etc..

Here we use nomic-embed-text , which takes a text and generates its embedding.


To find the similiarity between two text, 
we need to find the <u>**Cosine Similiarity**</u>.

Cosine Similarity =  (A.B) / |A|*|B|

#### RAG Pipeline

<u>Why Do We Need to Store **Documents as Chunks** Instead of One Embedding for One Document</u>?

Why Is **<u>Chunking Documents</u>** Important?

If we generate one embedding for one document without chunking it, we encounter the following problems:

1. Blurry or Inaccurate Embeddings

By compressing an entire document — which may contain many diverse topics — into a single vector, the resulting embedding becomes "blurry" or imprecise.

It fails to capture specific details effectively because the information is overly generalized.

2. Re-embedding on Every Start

Without a more optimized system, the current approach requires re-embedding all documents every time the program starts.

This is inefficient and computationally wasteful.

3. Context Window Limitation

Sending an entire large document to the LLM as context is problematic, as it can exceed the LLM's context window limit.

It only needs the specific instance that matches the user's query. But as we create an embedding for one whole document, we return the entire document content that matches the user's query, which is a very naive approach.

It can lead to:

- Truncation of information.
- Slow processing speeds.
- Causing the model to become "distracted" by too much irrelevant text.
- Making it harder to find the specific answer.

Basically, bloating the context window.

4. Best Score Always Exists

In this naive setup, the system will always return a "best" matching document based on cosine similarity, even if that document does not actually contain the answer to the user's query.

It forces a match where one might not exist.

We need to have a score threshold below which we should not consider the document.
<hr>

### Integrating a RAG Pipeline into an AI Agent — Agentic RAG

1. How do we integrate RAG into an AI Agent?

We can define the <u>**RAG pipeline as a tool**</u> that the agent can access and invoke whenever necessary. This is a common industry-standard approach to integrating retrieval capabilities into AI agents.

Instead of making retrieval a mandatory step for every user query, we expose it as an optional capability. The LLM can then analyse the user's query and decide whether it needs additional information from an external knowledge base.
Why expose RAG as a tool?
- Autonomous decision-making: The agent decides when external knowledge is required.
- Efficiency: Avoids unnecessary retrieval operations for queries the LLM can answer directly.
- Cost and latency reduction: Reduces unnecessary embedding searches, context tokens and processing time.
- Modularity: The RAG pipeline remains independent of the core agent logic, making it easier to maintain, test and upgrade.
- Scalability: Multiple knowledge bases can be exposed as separate tools without redesigning the agent architecture.

### 2. Implementation Steps
Step 1 — Define the RAG pipeline

Create a separate file containing the RAG logic, including the retrieval mechanism and knowledge base interaction.

Step 2 — Create a tool function

Define a function, for example, search_knowledge_base(), which internally invokes the search() method of the RAG pipeline.

The function accepts:
- query — The search query provided by the LLM.
- top_k — The number of relevant chunks to retrieve.
It returns the top K matching chunks from the knowledge base, along with their metadata where applicable.

Step 3 — Register the tool

Update the agent's tools list with the new tool's information, including its name, description and parameter schema.

The tool description is particularly important because it helps the LLM understand when, why and how to use the tool.

That's it! If the existing agent already supports dynamic tool calling, tool execution and processing tool responses, no changes to the core agent logic are necessary.

### 3. What is Agentic RAG?
Agentic RAG is an approach in which an AI agent exercises autonomous decision-making over the retrieval process rather than following a predefined, rigid retrieval workflow.

A traditional RAG system becomes a basic form of Agentic RAG when the LLM is given the ability to autonomously decide when to invoke the retrieval pipeline.

More advanced Agentic RAG systems can also reformulate search queries, perform multiple retrieval operations, select between different knowledge bases and evaluate whether the retrieved information is sufficient to answer the question.



### 4. Traditional RAG vs. Agentic RAG

| Traditional RAG | Agentic RAG |
| :--- | :--- |
| Retrieval is a predefined step. | Retrieval is decision-driven. |
| Typically retrieves for every query. | Retrieves only when deemed necessary. |
| Follows a fixed workflow. | Follows a dynamic workflow. |
| Limited autonomy. | Autonomous decision-making. |
| Typically performs a single retrieval operation. | Can perform multiple retrieval operations. |
| Retrieval is controlled by application logic. | Retrieval is guided by the LLM. |

### Key Takeaway

Instead of hardcoding **when** retrieval should happen, we provide the agent with the **ability to retrieve** and let it autonomously decide when to exercise that ability.

> In Traditional RAG, retrieval is a step in the pipeline.
> In Agentic RAG, retrieval becomes a capability of the agent.