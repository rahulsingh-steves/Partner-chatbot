# 🤖 Partner Strategy AI Assistant

Elevate your partnership strategy with the **Partner Strategy AI Assistant**. This powerful tool leverages advanced LLMs to help you build, analyze, and optimize your Ideal Partner Profile (IPP) in minutes.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenAI](https://img.shields.io/badge/LiteLLM-OpenAI-blue?style=for-the-badge)

## 🌟 Key Features

- **🔍 AI-Powered Discovery**: Simply enter your company domain, and the AI automatically analyzes your website to identify your likely partner program types and sales motions.
- **🛠️ IPP Quick Build**: Guided workflow to define your Ideal Partner Profile, including partner types, technical expertise required, and target customer segments.
- **📊 Strategy Preview**: Get instant estimates on:
  - **Target Partner Pool (TPP)**: Size and scope of your potential partner ecosystem.
  - **Good Partner Benchmark (GPB)**: Expected sourced revenue, activation rates, and time-to-first-deal.
- **📧 Actionable Outputs**: Receive a comprehensive summary via email or schedule a direct meeting for a deeper strategy audit.
- **🧬 Informatics Audit**: Optional feature to audit specific partner domains for advanced insights.

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- An API key for your preferred LLM (configured via `.env`)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/rahulsingh-steves/partner-chatbot-latest.git
   cd partner-chatbot-latest
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your keys:
   ```env
   MODEL_NAME=openai/gpt-4
   API_KEY=your_api_key_here
   EMAIL_SENDER=your_email@example.com
   EMAIL_PASSWORD=your_app_password
   ```

### Running the App

Launch the Streamlit interface:
```bash
streamlit run app_main.py
```

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **LLM Orchestration**: [LiteLLM](https://github.com/BerriAI/litellm)
- **Data Handling**: Pandas & JSON
- **Email/Calendar**: Custom SMTP & Google Meet Integration
- **Environment Management**: python-dotenv

## 📋 How It Works

1. **Quick Start**: User provides their domain and product focus.
2. **AI Mirroring**: The system "mirrors" the user's current program state using AI.
3. **IPP Definition**: User refines the target partner profile.
4. **Analysis**: AI generates a preview of the partnership strategy.
5. **Next Steps**: User captures the summary or book a meeting.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
