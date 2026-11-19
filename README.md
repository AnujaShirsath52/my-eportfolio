# Interactive Web Development e-Portfolio

A Flask + MySQL portfolio with five integration modules:
1. OpenAI-powered website blueprint generator.
2. MySQL contact form with admin record retrieval.
3. Razorpay Checkout order creation and signature verification (TEST MODE first).
4. Meta WhatsApp Cloud API send endpoint and webhook receiver.
5. OpenAI-powered contextual chatbot.

## Requirements
- Python 3.10+ recommended
- VS Code
- MySQL Server + MySQL Workbench
- OpenAI API account/key (API usage may be paid)
- Razorpay account (use test keys)
- Meta Developer account and WhatsApp Business Platform setup for WhatsApp

## Install and run (Windows / VS Code)
1. Extract the ZIP and open this folder in VS Code.
2. Open Terminal in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt:
   ```bat
   venv\\Scripts\\activate.bat
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. In MySQL Workbench, open and execute `database.sql`.
6. Copy `.env.example` to a new file named `.env`. Fill in your MySQL password and a private ADMIN_TOKEN.
7. Add your OpenAI API key to `OPENAI_API_KEY`.
8. Run:
   ```bash
   python app.py
   ```
9. Open `http://127.0.0.1:5000`.

## Account setup

### OpenAI (AI Builder + chatbot)
1. Sign in at https://platform.openai.com/
2. Open the API keys page and create a secret key.
3. Add it to `.env` as `OPENAI_API_KEY=...`.
4. Add billing/credits if required by your account. ChatGPT subscriptions and API billing are separate.
5. Restart Flask after changing `.env`.

### MySQL
1. Install/start MySQL Server.
2. Open MySQL Workbench and connect to localhost.
3. Run all statements in `database.sql`.
4. Put your local MySQL username/password in `.env`.
5. Submit the contact form. To view saved contacts, enter your ADMIN_TOKEN in the admin area.

### Razorpay
1. Create/sign in at https://dashboard.razorpay.com/
2. Switch to Test Mode.
3. Find API Keys and generate a test key pair.
4. Add Key ID and Key Secret to `.env`.
5. Restart Flask and use the ₹100 demo checkout. Use Razorpay's documented test payment details in the test checkout.
6. Never switch to live keys for a college demo. Live payments require business verification and compliance.

### WhatsApp Cloud API
1. Visit https://developers.facebook.com/ and create an app.
2. Add the WhatsApp product and open its API Setup page.
3. Use the temporary access token and Phone Number ID shown there.
4. Add a test recipient number and complete Meta's verification/recipient setup.
5. Put the access token and Phone Number ID in `.env`.
6. Send a message from the portfolio. Temporary tokens expire; create a suitable long-lived/system-user token for deployment.
7. For incoming messages, expose your local server using a secure HTTPS tunnel or deploy it, then configure callback URL `https://YOUR_PUBLIC_HOST/webhooks/whatsapp` and the verify token from `.env` in the Meta webhook settings. Subscribe to the `messages` webhook field. Configure `META_APP_SECRET` to validate webhook signatures.
8. WhatsApp messaging rules apply: user opt-in is required, and business-initiated messages generally need approved templates.

## What is truly live vs needs setup?
- AI Builder: real OpenAI API call once key and API billing are configured.
- Chatbot: real OpenAI API call once key and API billing are configured.
- Database: real MySQL insert and admin read once MySQL is running and `.env` is correct.
- Payment: real Razorpay test order + checkout + signature verification once test keys are added. Test mode does not move real money.
- WhatsApp: real Meta Cloud API message send once the business app, test recipient, token and phone ID are configured. Webhook receiver is implemented; public HTTPS callback configuration is still required for Meta to reach your local app.

## Security / demo notes
- Keep `.env` private. Never paste API secrets into HTML or JavaScript.
- `FLASK_DEBUG=1` is for local development only. Set it to `0` before deployment.
- Add HTTPS, CSRF protection, stronger admin authentication, proper user login/roles, webhook event validation and production monitoring before public deployment.
- This is a student learning project, not a production-ready payment or messaging platform.

## Separate project demos
The main portfolio includes a Projects section linking to five standalone one-page demos, each served by Flask:
- `/projects/ai-builder`
- `/projects/database`
- `/projects/payment`
- `/projects/whatsapp`
- `/projects/chatbot`

Replace the placeholder GitHub URL (`https://github.com/yourusername`) in `templates/index.html` with your actual profile link before presenting.


## Standalone project demo pages
The five integration pages use a premium dark, neon/glassmorphism interface and are available at `/projects/ai-builder`, `/projects/database`, `/projects/payment`, `/projects/whatsapp`, and `/projects/chatbot`.

## Portfolio additions (November 2026)
- Added a Tech Stack section with categorized programming, web, database, security, and workflow tools (without proficiency percentage claims).
- Added the Cyber Mind signature section: Build, Investigate, Learn, and Grow cards.
- Added a fictional, interactive mini SOC alert-investigation scenario with answer feedback and reset control.
- Added a learning journey timeline, currently exploring tags, Snort and Elastic lab practice labels, and SOC Analyst career-goal section.
- Existing project cards, GitHub link, and five standalone Toolkit demo routes remain in place.

