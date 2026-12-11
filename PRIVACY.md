# Privacy Policy

Last updated: December 11, 2026

This repository is a personal, non-commercial research project by an independent researcher. Its code calls the YouTube Data API (YouTube API Services) to read public YouTube data. By using YouTube data through this project you are also bound by the YouTube Terms of Service (https://www.youtube.com/t/terms) and the Google Privacy Policy (https://policies.google.com/privacy).

## What data is read
- Public video data: video IDs, titles, descriptions, publish dates, durations and public statistics (views, likes, comment counts).
- Public channel data: channel IDs, titles and upload lists of channels that posted the videos above.
- Public comments: comment IDs, comment text, publish and update dates and like counts.
- Commenter channel IDs, if used, are stored only as a salted one-way hash so that the same person is not counted twice. No names, emails, sign-in data or private data are collected.

The tool has no user accounts, no sign-in (no OAuth), no cookies and no tracking. It is run only by the developer, on the developer's own computer.

## How the data is used
Only to compute aggregate research measures: counts and shares of comment topics (for example, comments that describe switching between diabetes devices) per product and quarter. No attempt is made to identify individuals or infer sensitive characteristics about them.

## What is published
Only aggregate numbers, labelled as the developer's own estimates and not as YouTube data. No comment text, commenter names, commenter IDs or other raw API data is published, shared or sold. This repository does not contain raw YouTube API data.

## Storage and deletion
Raw API data is stored privately on the developer's computer and is refreshed or deleted within 30 days, as the YouTube API Services Developer Policies require. Statistics and derived metrics are kept only as long as the YouTube API Services policies allow.

To ask for removal of any data about you, open an issue in this repository or contact the developer at zkp5024@gmail.com. Requests are handled within 7 days. This project never asks for access to your Google account; you can review apps connected to your account at https://security.google.com/settings/security/permissions.
