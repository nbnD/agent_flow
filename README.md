# Outcome-Driven Sales Agent (API)

Overview

This repository contains the backend API for an outcome-driven sales agent.

The system:

  - qualifies incoming leads

  - decides what action should be taken today

  - tracks execution outcomes

  - automatically adjusts next actions based on what actually happens

It is designed to remove decision fatigue and missed follow-ups from sales workflows.

This is not a CRM and not a chatbot.
It is a decision engine that tells agents exactly what to do next.

## Core Capabilities

- Lead intake and qualification

- Priority-based task generation
 
- Daily “what to do today” view

- Task completion tracking

- Outcome logging (reply, inspection booked, etc.)

- Outcome-aware follow-up logic (self-driving workflow)

## Philosophy

- Outcome > activity

- Decisions > dashboards

- Systems > memory

- Explainable logic > black boxes

The API is intentionally minimal and opinionated to support a focused execution workflow.

## API Scope (MVP)

- Buyer leads only

- Limited task types (call, send matches, inspection, follow-up)

- Outcome-driven task progression

- No UI, no notifications, no sellers, no analytics

- UI and integrations are intentionally excluded at this stage.

## Tech Stack (kept simple)

- FastAPI

- SQLAlchemy

- PostgreSQL

(Details intentionally minimal — this repo is product-focused, not framework-focused.)

# Status

MVP-ready backend API for live demos and product validation.