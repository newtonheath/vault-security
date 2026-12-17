# Source this file from bash or zsh; it does not change any environment by itself.
without_tokens() {
  # Remove known inherited tokens before a provider injects this app's set.
  env \
    -u DEMO_TOKEN \
    -u DEMO_EXTRA_TOKEN \
    -u JIRA_TOKEN \
    -u JIRA_API_TOKEN \
    -u GITHUB_TOKEN_READONLY \
    -u GITHUB_TOKEN \
    -u GH_TOKEN \
    -u GITLAB_TOKEN \
    -u GL_TOKEN \
    -u OPENAI_API_KEY \
    -u ENMAAS_KEY \
    "$@"
}
