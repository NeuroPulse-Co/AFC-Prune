---
title: Under one fair protocol, does corrected PGI select better filters than simple scores?
date: '2026-12-01'
authors:
- Dewmina Wijekoon
workstream: W2
study: s1-baselines
summary: We compare twelve ways of choosing which convolutional filters to keep, including our corrected
  Principal Gradient Importance (PGI), at six pruning budgets and seven recovery levels, on three separately
  trained models. PGI beats random choice when little is retrained, but loses to simple scores such as
  Taylor importance and weight magnitude, and once the whole network is fine-tuned the choice of filters
  barely matters.
draft: true
---

<!-- Draft post written from the study record. Follow standards/STYLE.md, remove every TODO,
     then set draft: false. Posts double as thesis-chapter drafts. -->

## The question

TODO: what we wanted to know, and why it matters for the project.

## What we expected

TODO: our hypothesis and the result that would have confirmed it.

## What we did

TODO: the setup in plain words; link the code and the runs.

## What happened

TODO: the results, with a figure and a caption that says what to look at.

## Why we think it happened

TODO: our explanation, and how confident we are in it.

## What comes next

TODO: the decision this result leads to.
