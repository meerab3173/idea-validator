# Used only when SIMULATE_BAD_RELEASE is ticked: the same image, but the container exits on start,
# so the rollout fails and the pipeline must roll back automatically.
ARG BASE
FROM ${BASE}
CMD ["python", "-c", "import sys; print('simulated bad release: exiting'); sys.exit(1)"]
