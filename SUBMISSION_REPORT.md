# Submission Report | NLP Applications Assignment 1 PS-4
**Topic:** Sentiment and Emotion Analysis of Customer Support Conversations Using LLMs  
**Student / Group:** [Complete from student records]  
**Environment:** Prayogshala Virtual Lab [insert actual lab details]

## Objective
Identify customer sentiment and emotions at each message, detect issue category and trend, explain escalations using direct customer evidence, and visualize results.

## Method
Input JSON -> preprocessing (remove duplicate conversation IDs, invalid/blank messages; preserve sequence/speakers) -> Ollama local LLM (system and user prompt) -> strict JSON validation -> results and prompt logs -> Streamlit dashboard.

## Dataset
50 **synthetic** sample conversations for functional demonstration, across six issue categories. Replace or supplement with 50 genuinely anonymized/permitted collected conversations if required for the dataset criterion. A separate supplied challenge conversation is included.

## Prompt design
System prompt constrains sentiment and emotion labels, demands exact evidence, preserves agent context, and prevents treating conditional acceptance or an agent promise as satisfaction. User prompt provides complete conversation and required JSON shape. Model raw responses and prompts are saved by the runner.

## Challenge analysis and justification
Message 1: Negative/frustration, evidence: 'contacted you three times' and 'Nobody has resolved it.'  
Message 2: Negative/disappointment, evidence: 'extremely disappointed' and 'want this corrected immediately.'  
Message 3: Neutral or Negative/conditional acceptance, evidence: 'wait only until tomorrow for an update.'  
Conversation: Negative, largely unchanged despite a billing investigation. Category: billing. Human follow-up: yes, because of repeated unresolved contacts and a deadline. Final message is **not satisfaction**; the customer is conditionally waiting for an update.

## Evaluation and limitations
Run unit tests and inspect outputs/errors.json. The application rejects malformed JSON/evidence and records errors instead of inventing predictions. LLM confidence scores are subjective and uncalibrated. Dashboard numbers are available only after actual inference.

## Required evidence to insert after lab execution
1. [Screenshot: Prayogshala Virtual Lab portal with student's credentials]
2. [Screenshot: terminal executing local model and analysis]
3. [Screenshot: dashboard showing trends and escalation categories]
4. [Screenshot: five analyzed conversations]
5. [Screenshot: challenge JSON output with evidence/confidence]

**Submission status:** Source code and demo dataset prepared. Actual model-run outputs, lab screenshots, and verification of dataset permission remain to be completed by the student.
