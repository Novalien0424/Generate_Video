# AWS Architecture Icons: sources

Fetched 2026-11-14. Files in `icons/` are byte-for-byte copies from the official package (not edited, recoloured or renamed inside).

## Source

- Source page: https://aws.amazon.com/architecture/icons/ ("AWS architecture icons"; page metadata says last updated 2026-11-12)
- Download URL (the page's "Icon package" button): https://d1.awsstatic.com/onedam/marketing-channels/website/public/shared/architecture-icon-release/Icon-package_07312026.5846e92413caa21490223536cc97f1269e44fa92.zip
- Release: `Icon-package_07312026`, dated 2026-07-31 in the file and folder names. The page prints no release name; by its own schedule ("Q3 (end of July)") this is the Q3 2026 release, and no Q4 release exists.
- Zip size: 13,988,918 bytes
- Zip sha256: `d2d166c453526471749d520e0db022c459abef759d2946cf2dd1d1c992dc6526`
- Package contents: `Architecture-Service-Icons_07312026/`, `Architecture-Group-Icons_07312026/`, `Category-Icons_07312026/`, `Resource-Icons_07312026/` (SVG and PNG only; no licence or readme file inside the zip).

## Permission text (verbatim from the source page)

> To help you build diagrams, this page has Amazon Web Services (AWS) product icons, resources, and tools you can use. We allow customers and partners to use these toolkits and assets to create architecture diagrams.

> AWS architecture icons are designed to be simple, so you can easily use them in diagrams. You can also put icons in materials like whitepapers, presentations, data sheets, and posters.

> You can build diagrams with preexisting libraries on third-party tools. Check that you’re using up-to-date icons, because some libraries may contain legacy icon sets.

> Architecture icon packages are released on a quarterly basis: Q1 (end of January), Q2 (end of April), and Q3 (end of July). No releases occur in Q4.

## Trademark note

The icons page itself carries no trademark sentence, only the footer "© 2026, Amazon Web Services, Inc. or its affiliates. All rights reserved." The separate AWS Trademark Guidelines page (https://aws.amazon.com/trademark-guidelines/, fetched the same day) contains these sentences that bear on icon use (verbatim):

> You will not imitate the trade dress or “look and feel” of any AWS website, including without limitation, the branding, color combinations, fonts, graphic designs, product icons, or other elements associated with AWS.

> In most cases, AWS does not provide licenses or other authorization for use of AWS content in third party publications, including screenshots, diagrams, code, documentation, or other copyrightable materials. However, AWS does not object to limited fair use of such materials for educational or non-profit purposes.

Only those two sentences were read from the guidelines page; read the full page before any use beyond an internal architecture-diagram training video.

## File map

All service icons are the 64 px SVG from `Architecture-Service-Icons_07312026/` (no 48 px fallback was needed). Resource icons exist only at 48 px. Paths are relative to the zip root.

| File in `icons/` | Path inside the zip | Official name |
|---|---|---|
| `s3.svg` | `Architecture-Service-Icons_07312026/Arch_Storage/64/Arch_Amazon-Simple-Storage-Service_64.svg` | Amazon Simple Storage Service (Amazon S3) |
| `ecr.svg` | `Architecture-Service-Icons_07312026/Arch_Containers/64/Arch_Amazon-Elastic-Container-Registry_64.svg` | Amazon Elastic Container Registry (Amazon ECR) |
| `parameter-store.svg` | `Architecture-Service-Icons_07312026/Arch_Management-Tools/64/Arch_AWS-Systems-Manager_64.svg` | AWS Systems Manager (substitute for Parameter Store, a capability of AWS Systems Manager) |
| `secrets-manager.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Secrets-Manager_64.svg` | AWS Secrets Manager |
| `bedrock.svg` | `Architecture-Service-Icons_07312026/Arch_Artificial-Intelligence/64/Arch_Amazon-Bedrock_64.svg` | Amazon Bedrock |
| `iot-core.svg` | `Architecture-Service-Icons_07312026/Arch_Internet-of-Things/64/Arch_AWS-IoT-Core_64.svg` | AWS IoT Core |
| `api-gateway.svg` | `Architecture-Service-Icons_07312026/Arch_Networking-Content-Delivery/64/Arch_Amazon-API-Gateway_64.svg` | Amazon API Gateway |
| `lambda.svg` | `Architecture-Service-Icons_07312026/Arch_Compute/64/Arch_AWS-Lambda_64.svg` | AWS Lambda |
| `kinesis.svg` | `Architecture-Service-Icons_07312026/Arch_Analytics/64/Arch_Amazon-Kinesis_64.svg` | Amazon Kinesis |
| `kinesis-data-streams.svg` | `Architecture-Service-Icons_07312026/Arch_Analytics/64/Arch_Amazon-Kinesis-Data-Streams_64.svg` | Amazon Kinesis Data Streams |
| `kinesis-video-streams.svg` | `Architecture-Service-Icons_07312026/Arch_Analytics/64/Arch_Amazon-Kinesis-Video-Streams_64.svg` | Amazon Kinesis Video Streams |
| `kinesis-video-streams-media.svg` | `Architecture-Service-Icons_07312026/Arch_Media-Services/64/Arch_Amazon-Kinesis-Video-Streams_64.svg` | Amazon Kinesis Video Streams |
| `elasticache.svg` | `Architecture-Service-Icons_07312026/Arch_Databases/64/Arch_Amazon-ElastiCache_64.svg` | Amazon ElastiCache |
| `sqs.svg` | `Architecture-Service-Icons_07312026/Arch_Application-Integration/64/Arch_Amazon-Simple-Queue-Service_64.svg` | Amazon Simple Queue Service (Amazon SQS) |
| `sns.svg` | `Architecture-Service-Icons_07312026/Arch_Application-Integration/64/Arch_Amazon-Simple-Notification-Service_64.svg` | Amazon Simple Notification Service (Amazon SNS) |
| `ses.svg` | `Architecture-Service-Icons_07312026/Arch_Business-Applications/64/Arch_Amazon-Simple-Email-Service_64.svg` | Amazon Simple Email Service (Amazon SES) |
| `cloudfront.svg` | `Architecture-Service-Icons_07312026/Arch_Networking-Content-Delivery/64/Arch_Amazon-CloudFront_64.svg` | Amazon CloudFront |
| `elb.svg` | `Architecture-Service-Icons_07312026/Arch_Networking-Content-Delivery/64/Arch_Elastic-Load-Balancing_64.svg` | Elastic Load Balancing (ELB) |
| `ecs.svg` | `Architecture-Service-Icons_07312026/Arch_Containers/64/Arch_Amazon-Elastic-Container-Service_64.svg` | Amazon Elastic Container Service (Amazon ECS) |
| `eks.svg` | `Architecture-Service-Icons_07312026/Arch_Containers/64/Arch_Amazon-Elastic-Kubernetes-Service_64.svg` | Amazon Elastic Kubernetes Service (Amazon EKS) |
| `aurora.svg` | `Architecture-Service-Icons_07312026/Arch_Databases/64/Arch_Amazon-Aurora_64.svg` | Amazon Aurora |
| `dynamodb.svg` | `Architecture-Service-Icons_07312026/Arch_Databases/64/Arch_Amazon-DynamoDB_64.svg` | Amazon DynamoDB |
| `documentdb.svg` | `Architecture-Service-Icons_07312026/Arch_Databases/64/Arch_Amazon-DocumentDB_64.svg` | Amazon DocumentDB (with MongoDB compatibility) |
| `amazon-mq.svg` | `Architecture-Service-Icons_07312026/Arch_Application-Integration/64/Arch_Amazon-MQ_64.svg` | Amazon MQ |
| `waf.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-WAF_64.svg` | AWS WAF |
| `amplify.svg` | `Architecture-Service-Icons_07312026/Arch_Front-End-Web-Mobile/64/Arch_AWS-Amplify_64.svg` | AWS Amplify |
| `route53.svg` | `Architecture-Service-Icons_07312026/Arch_Networking-Content-Delivery/64/Arch_Amazon-Route-53_64.svg` | Amazon Route 53 |
| `cognito.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_Amazon-Cognito_64.svg` | Amazon Cognito |
| `guardduty.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_Amazon-GuardDuty_64.svg` | Amazon GuardDuty |
| `security-hub.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Security-Hub_64.svg` | AWS Security Hub |
| `inspector.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_Amazon-Inspector_64.svg` | Amazon Inspector |
| `kms.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Key-Management-Service_64.svg` | AWS Key Management Service (AWS KMS) |
| `certificate-manager.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Certificate-Manager_64.svg` | AWS Certificate Manager (ACM) |
| `network-firewall.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Network-Firewall_64.svg` | AWS Network Firewall |
| `iam-identity-center.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-IAM-Identity-Center_64.svg` | AWS IAM Identity Center |
| `iam.svg` | `Architecture-Service-Icons_07312026/Arch_Security-Identity/64/Arch_AWS-Identity-and-Access-Management_64.svg` | AWS Identity and Access Management (IAM) |
| `cloudtrail.svg` | `Architecture-Service-Icons_07312026/Arch_Management-Tools/64/Arch_AWS-CloudTrail_64.svg` | AWS CloudTrail |
| `cloudwatch.svg` | `Architecture-Service-Icons_07312026/Arch_Management-Tools/64/Arch_Amazon-CloudWatch_64.svg` | Amazon CloudWatch |
| `backup.svg` | `Architecture-Service-Icons_07312026/Arch_Storage/64/Arch_AWS-Backup_64.svg` | AWS Backup |
| `ec2.svg` | `Architecture-Service-Icons_07312026/Arch_Compute/64/Arch_Amazon-EC2_64.svg` | Amazon Elastic Compute Cloud (Amazon EC2) |
| `res-client.svg` | `Resource-Icons_07312026/Res_General-Icons/Res_48_Light/Res_Client_48_Light.svg` | Client (general resource icon) |
| `res-mobile.svg` | `Resource-Icons_07312026/Res_General-Icons/Res_48_Light/Res_Mobile-client_48_Light.svg` | Mobile client (general resource icon) |
| `res-camera.svg` | `Resource-Icons_07312026/Res_General-Icons/Res_48_Light/Res_Camera_48_Light.svg` | Camera (general resource icon) |
| `res-database.svg` | `Resource-Icons_07312026/Res_General-Icons/Res_48_Light/Res_Database_48_Light.svg` | Database (general resource icon) |
| `res-users.svg` | `Resource-Icons_07312026/Res_General-Icons/Res_48_Light/Res_Users_48_Light.svg` | Users (general resource icon) |
| `res-parameter-store.svg` | `Resource-Icons_07312026/Res_Management-Governance/Res_AWS-Systems-Manager_Parameter-Store_48.svg` | AWS Systems Manager Parameter Store (resource icon) |
| `res-iot-camera.svg` | `Resource-Icons_07312026/Res_IoT/Res_AWS-IoT_Thing_Camera_48.svg` | AWS IoT thing: camera (resource icon) |

Official names are the names AWS uses in its documentation (long form with the abbreviation on first mention). The package itself only carries the hyphenated file names, and the names were not re-checked one by one against each product page on the fetch date.

## Substitutions, extras and not found

- `parameter-store.svg` is the **AWS Systems Manager** service icon. Parameter Store is a capability of Systems Manager and has no service icon in the package.
- Extra: `res-parameter-store.svg` is the dedicated Parameter Store *resource* icon (48 px, pink line art, no filled square), for use when the Systems Manager tile would mislead.
- `kinesis-video-streams.svg` comes from the Analytics category (purple, matches the other Kinesis icons). The package also ships the same glyph in the Media Services category (orange); that copy is `kinesis-video-streams-media.svg`.
- `elasticache.svg` is the Amazon ElastiCache icon; the package has no separate Valkey icon.
- `security-hub.svg` is `Arch_AWS-Security-Hub_64.svg`; the package has no separate icon for AWS Security Hub CSPM.
- `res-client`, `res-mobile`, `res-camera`, `res-database`, `res-users` are the light-background variants (`Res_48_Light`, dark #232F3D line on transparent). `Res_48_Dark` (white line) was not copied.
- Extra: `res-iot-camera.svg` is the AWS IoT "thing: camera" resource icon (green line art), an alternative to the generic `res-camera`.
- Not found: nothing. Every requested service had a 64 px SVG.

## Contact sheet

`contact-sheet.png` shows every copied icon with its file name, rasterised with ImageMagick for review only. Use the SVGs, not the sheet, in the video.
