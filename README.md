CrisisRelief AI 🆘

A Self-Correcting Multi-Agent Swarm Turning Web Noise into Verified Life-Safety Action Plans

![Project Banner](images/banner.png)

Track

Tech Stack

Status

Agents for Good

Google ADK, Gemini 2.5 Flash Lite, Streamlit, Docker

🟢 Deployment Ready

📖 Table of Contents

The Problem

The Solution

Architecture

Key Features

Setup & Installation

Deployment (Docker)

Future Roadmap

🚨 The Problem

"In the Golden Hour, confusion costs lives."

When a disaster strikes (floods, wildfires, earthquakes), the biggest threat isn't just the event itself—it's Information Overload.

Scattered Data: Critical info is fragmented across local news, government sites, and social media.

Web Noise: Search results are 80% ads, cookies, and SEO spam.

The Hallucination Risk: Standard AI chatbots often "guess" answers, which is dangerous when a user needs a specific, verified evacuation route.

The Gap: Civilians don't need a chatty bot; they need a Director of Logistics that filters noise and provides a verified plan.

💡 The Solution

CrisisRelief AI is an autonomous Multi-Agent System that acts as a "Digital First Responder." Instead of asking the user to search, the system deploys a swarm of agents to:

Scan real-time global news for threat verification.

Locate specific logistical resources (shelters, hotlines) active right now.

Synthesize a survival action plan.

Audit its own work using a Reflexion Loop to ensure safety compliance.

🏗️ Architecture

We utilized the Google Agent Development Kit (ADK) to build a Sequential Multi-Agent Architecture with a Reflexion Loop.

![System Architecture](images/architecture.png)

The Agent Swarm (Powered by Gemini 2.5 Flash Lite)

📡 Agent 1: The Scanner (Context Gatherer) -> Indexes real-time warnings.

🚑 Agent 2: The Logistics Coordinator (Resource Locator) -> Hunts for addresses/phone numbers.

📝 Agent 3: The Safety Director (Synthesis) -> Drafts the action plan.

🕵️ Agent 4: The QA Auditor (The Loop) -> Rejects the plan if safety score < 85.

⚡ Key Technical Features

1. Self-Correction Loop (Reflexion Pattern)

Unlike standard chains, our system includes a Quality Assurance Loop. The QA Agent evaluates the plan and outputs a score (0-100). If the score is below 85, the system rejects the plan, passes the critique back to the Coordinator, and forces a rewrite.

2. Context Engineering (Compaction Engine)

Disaster data is noisy. We implemented a custom ContextManager class to process search results before the LLM reads them. This heuristic filtering removes ads and truncated snippets, reducing token usage by ~60%.

3. Google ADK & Async Runners

We implemented the Google Agent Development Kit using InMemorySessionService for state management and asyncio runners for non-blocking agent execution.

💻 Setup & Installation

Prerequisites

Python 3.10+

Google AI Studio API Key

1. Clone the Repository

git clone 
cd DreamTeam


2. Install Dependencies

pip install -r requirements.txt
# Ensure google-adk is installed (refer to hackathon instructions for specific source)


3. Configure API Key

Create a .env file or export your key:

export GOOGLE_API_KEY="your_api_key_here"


4. Run the Application

streamlit run app.py


🐳 Deployment (Docker)

This project includes a Dockerfile for easy containerization and deployment to Google Cloud Run.

1. Build the Image

docker build -t crisis-relief-agent .


2. Run the Container

docker run -p 8080:8080 -e GOOGLE_API_KEY="your_key" crisis-relief-agent


📂 Repository Structure

crisis-relief-ai/
├── app.py              # Main Application Code (Streamlit + ADK)
├── Dockerfile          # Container configuration
├── requirements.txt    # Python dependencies
├── README.md           # Documentation
└── images/             # Folder for screenshots and diagrams
    ├── banner.png
    └── architecture.png


🔮 Future Roadmap

Multimodal Damage Assessment: Allow users to upload photos of floodwaters for AI classification.

Parallel Execution: Refactor runners to use asyncio.gather() for faster throughput.

SMS Integration: Deploy via Twilio to serve users without stable 4G data.