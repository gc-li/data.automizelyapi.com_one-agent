FROM asia-east1-docker.pkg.dev/aftership-admin/ci-artifacts/python-onbuild:python-3.10

RUN make deploy-image

RUN curl https://dl.google.com/dl/cloudsdk/release/google-cloud-sdk.tar.gz > /tmp/google-cloud-sdk.tar.gz

RUN mkdir -p /usr/local/gcloud \
  && tar -C /usr/local/gcloud -xvf /tmp/google-cloud-sdk.tar.gz \
  && /usr/local/gcloud/google-cloud-sdk/install.sh --quiet

ENV PATH $PATH:/root/.local/bin:/usr/local/gcloud/google-cloud-sdk/bin

ENV GOOGLE_APPLICATION_CREDENTIALS data/credentials/gcp_sa_credentials.json

ENV GRADIO_SERVER_NAME="0.0.0.0"

EXPOSE 9080

CMD sh ./cmd/run_server.sh
