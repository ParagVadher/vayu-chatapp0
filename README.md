# Scalable Chat Platform

A Django-based real-time messaging application scaffold. The checked-in project settings describe integrations for AWS DynamoDB, Amazon Kinesis Data Streams, and Amazon S3, alongside Django Channels and Redis configuration. This README separates integrations that are actually evidenced by the files currently present from settings that merely reserve configuration for a future or separately implemented integration.

> **AWS implementation status:** The available workspace contains the Django project package, but not the `users` or `messaging` application source imported by the project. AWS service clients, database access code, table schemas, stream producers/consumers, and S3 read/write code therefore could not be verified here. Treat DynamoDB, Kinesis, and S3 below as **configured/intended integrations**, not proof that each service is currently called at runtime. See [settings.py](settings.py#L184-L212).

## Contents

- [Project overview](#project-overview)
- [AWS services](#aws-services)
- [AWS configuration reference](#aws-configuration-reference)
- [Local development and AWS access](#local-development-and-aws-access)
- [Security and operational notes](#security-and-operational-notes)
- [What is not established by this repository snapshot](#what-is-not-established-by-this-repository-snapshot)

## Project overview

The project uses Django for HTTP views and URL routing, Django REST Framework for API configuration, and Django Channels/Daphne for an ASGI application with WebSocket routes. The ASGI entry point wires HTTP handling to a WebSocket router and custom token-auth middleware; see [asgi.py](asgi.py) and [urls.py](urls.py). The project settings describe the application as an end-to-end encrypted messaging platform, but this snapshot does not contain the message-encryption implementation, so the encryption behavior cannot be assessed from these files alone.

The settings also configure SQLite as Django's default relational database, Redis as the Django cache backend, and an in-memory Channels layer by default. These are separate from the AWS integrations described below. In particular, DynamoDB is not configured as Django's `DATABASES['default']` backend in the available settings; application-level DynamoDB access may be implemented in the missing app code.

## AWS services

### 1. Amazon DynamoDB — configured/intended; runtime use not verified

DynamoDB is the most explicitly represented AWS integration in the settings:

- A `USE_DYNAMODB` feature flag controls whether the application should use DynamoDB. It defaults to `False`, so deployments must opt in explicitly.
- Five table names are configurable. Defaults are `scalable-users`, `scalable-messages`, `scalable-connections`, `scalable-rooms`, and `scalable-room-members`.
- The names suggest storage for users, messages, live/persistent connection metadata, chat rooms, and room membership respectively. These purposes are inferred from the names; their actual schemas, keys, indexes, capacity mode, TTL behavior, and access patterns are not present in the available source.
- `DYNAMODB_ENDPOINT_URL` can point the SDK at a local DynamoDB-compatible endpoint. The settings comment gives `http://localhost:8000` as the local Docker example.
- The settings module contains a comment describing DynamoDB access through Boto3, but no Boto3 client/resource creation or DynamoDB operations are present in the files inspected.
- Django's own configured database remains SQLite (`db.sqlite3`); DynamoDB, if used, would be an application-level integration rather than Django's default ORM database based on the visible settings.

### 2. Amazon Kinesis Data Streams — stream configured; runtime use not verified

The settings define `KINESIS_STREAM_NAME`, defaulting to `chat-analytics`. This indicates an intended Kinesis Data Streams integration, likely for chat or application analytics based on the stream name. No Kinesis producer, consumer, event schema, delivery guarantee, retention setting, shard configuration, or AWS resource definition is present in the available files. The existence of the setting does not establish that events are currently being sent to a stream.

### 3. Amazon Simple Storage Service (Amazon S3) — bucket configured; runtime use not verified

The settings define `S3_LOGS_BUCKET`, defaulting to `chat-logs-bucket`, which indicates an intended S3 destination for logs. The available files do not show S3 upload/download calls, object-key conventions, lifecycle rules, encryption settings, bucket policy, or whether the bucket is provisioned. Django logging in the visible settings writes to a local rotating log file (`logs/chat.log`) and the console; this alone does not send logs to S3.

### AWS services not evidenced

No configuration or implementation for AWS Lambda, API Gateway, Cognito, RDS, EC2, ECS/EKS, Elastic Beanstalk, CloudFront, SNS, SQS, Secrets Manager, Systems Manager Parameter Store, CloudWatch, IAM role provisioning, or infrastructure-as-code appears in the available project files. This is limited to the inspected workspace snapshot and should not be read as a claim about infrastructure maintained elsewhere.

## AWS configuration reference

All AWS settings are read from environment variables in [settings.py](settings.py#L184-L212). Values shown below are defaults from the code, not necessarily the values used in a deployed environment.

| Variable | Default | Purpose / notes |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | unset | Optional explicit access key setting. Prefer short-lived credentials or an attached IAM role in AWS rather than long-lived user keys. |
| `AWS_SECRET_ACCESS_KEY` | unset | Optional explicit secret key setting. Never commit a real value. |
| `AWS_REGION` | `us-east-1` | Region expected for AWS SDK operations unless overridden by the environment or SDK credential/configuration chain. |
| `USE_DYNAMODB` | `False` | DynamoDB application feature flag. The code compares the value to the exact string `True`; set it accordingly to enable. |
| `DYNAMODB_USERS_TABLE` | `scalable-users` | Configurable users table name. |
| `DYNAMODB_MESSAGES_TABLE` | `scalable-messages` | Configurable messages table name. |
| `DYNAMODB_CONNECTIONS_TABLE` | `scalable-connections` | Configurable connections table name. |
| `DYNAMODB_ROOMS_TABLE` | `scalable-rooms` | Configurable rooms table name. |
| `DYNAMODB_ROOM_MEMBERS_TABLE` | `scalable-room-members` | Configurable room-membership table name. |
| `DYNAMODB_ENDPOINT_URL` | unset | Optional custom endpoint, intended to support local DynamoDB development. |
| `KINESIS_STREAM_NAME` | `chat-analytics` | Configurable Kinesis stream name. |
| `S3_LOGS_BUCKET` | `chat-logs-bucket` | Configurable S3 bucket name intended for logs. |

The project also defines `ENCRYPTION_KEY_SECRET`, with the placeholder default `your-encryption-key`. Despite its name, the visible settings do not retrieve this value from AWS Secrets Manager or another AWS secrets service. See the security notes below.

## Local development and AWS access

1. Provide the project dependencies and Django apps required by the complete application. Dependency manifests and the `users` and `messaging` applications are not included in this workspace snapshot, so a complete installation/run procedure cannot be confirmed from the available files.
2. For local-only work, leave `USE_DYNAMODB` disabled unless the relevant application code and local DynamoDB endpoint are available.
3. For DynamoDB Local, configure `DYNAMODB_ENDPOINT_URL` to the local endpoint (the settings comment uses `http://localhost:8000`). Ensure the local tables exist; this project snapshot does not include table-creation scripts or migrations for DynamoDB.
4. For AWS-hosted services, set `AWS_REGION` and the relevant table/stream/bucket variables to resources provisioned in the same intended account and region. Supply credentials through the standard AWS credential chain or a workload IAM role where possible. Explicit environment access keys are supported by settings but should not be the default production credential strategy.
5. Create and configure the required AWS resources and least-privilege permissions separately. No CloudFormation, CDK, Terraform, SAM, or other provisioning definitions are present in the available files.

Do not create a bucket, stream, or table based solely on a default name without first checking the target AWS account and region; resource names may already be in use or may be placeholders.

## Security and operational notes

- **Credentials:** Keep AWS secrets out of source control and logs. Prefer IAM roles and temporary credentials for AWS compute environments. Restrict permissions to only the required tables, stream, and bucket operations.
- **Django secret:** `SECRET_KEY` has an insecure development fallback in settings. Set a unique secret through the environment and disable debug mode in production.
- **Encryption key:** `ENCRYPTION_KEY_SECRET` also has a placeholder fallback. Do not rely on that fallback for real cryptographic protection. The visible project settings do not demonstrate AWS KMS or Secrets Manager integration.
- **DynamoDB access:** The project must have an explicit resource policy/identity policy permitting the operations used by the missing application code. The required actions and resource ARNs cannot be determined without that code.
- **S3 logging:** If S3 log delivery is implemented elsewhere, configure private bucket access, encryption at rest, retention/lifecycle, and avoid placing credentials or sensitive plaintext message contents in logs. These are operational recommendations; no such S3 controls are shown here.
- **Kinesis analytics:** Define the event payload, partition-key strategy, retention, consumers, and failure/retry behavior before enabling production traffic. None are specified in this snapshot.
- **Local vs deployed behavior:** `USE_DYNAMODB` defaults off; Kinesis and S3 have names configured but no corresponding enable flags in this settings file. Actual behavior depends on application code outside the available snapshot.

## What is not established by this repository snapshot

The available files do not establish:

- Whether AWS operations are actually invoked by the application at runtime.
- DynamoDB table keys, secondary indexes, item formats, encryption, backups, TTL, or throughput/billing mode.
- Which Kinesis records are produced, how they are consumed, or whether the stream exists.
- Whether S3 receives application logs, what objects are written, or how the bucket is secured.
- Which AWS account, region, deployment platform, network topology, or IAM roles are used in production.
- Whether the `users` and `messaging` app implementations match the settings and comments.

To make this inventory definitive, add or include the missing application source, dependency manifest, and deployment/infrastructure configuration, then verify the AWS client calls and deployed resources against the target account.
