# Invoking Lambda with events from other AWS services

AWS Lambda
Developer Guide
Invoking Lambda with events from other AWS services
Some AWS services can directly invoke Lambda functions using triggers. These services push 
events to Lambda, and the function is invoked immediately when the speciﬁed event occurs. 
Triggers are suitable for discrete events and real-time processing. When you create a trigger using 
the Lambda console, the console interacts with the corresponding AWS service to conﬁgure the 
event notiﬁcation on that service. The trigger is actually stored and managed by the service that 
generates the events, not by Lambda.
The events are data structured in JSON format. The JSON structure varies depending on the service 
that generates it and the event type, but they all contain the data that the function needs to 
process the event.
A function can have multiple triggers. Each trigger acts as a client invoking your function 
independently, and each event that Lambda passes to your function has data from only one 
trigger. Lambda converts the event document into an object and passes it to your function handler.
Depending on the service, the event-driven invocation can be synchronous or asynchronous.
• For synchronous invocation, the service that generates the event waits for the response from 
your function. That service deﬁnes the data that the function needs to return in the response. 
The service controls the error strategy, such as whether to retry on errors.
• For asynchronous invocation, Lambda queues the event before passing it to your function. When 
Lambda queues the event, it immediately sends a success response to the service that generated 
the event. After the function processes the event, Lambda doesn’t return a response to the 
event-generating service.
Creating a trigger
The easiest way to create a trigger is to use the Lambda console. When you create a trigger using 
the console, Lambda automatically adds the required permissions to the function's resource-based 
policy.
To create a trigger using the Lambda console
1.
Open the Functions page of the Lambda console.
2.
Select the function you want to create a trigger for.
Creating a trigger
1112

AWS Lambda
Developer Guide
3.
In the Function overview pane, choose Add trigger.
4.
Select the AWS service you want to invoke your function.
5.
Fill out the options in the Trigger conﬁguration pane and choose Add. Depending on the AWS 
service you choose to invoke your function, the trigger conﬁguration options will be diﬀerent.
Services that can invoke Lambda functions
The following table lists services that can invoke Lambda functions.
Service
Method of invocation
Amazon Managed Streaming 
for Apache Kafka
Event source mapping
Self-managed Apache Kafka
Event source mapping
Amazon API Gateway
Event-driven; synchronous invocation
AWS CloudFormation
Event-driven; asynchronous invocation
Amazon CloudWatch Logs
Event-driven; asynchronous invocation
AWS CodeCommit
Event-driven; asynchronous invocation
AWS CodePipeline
Event-driven; asynchronous invocation
Amazon Cognito
Event-driven; synchronous invocation
AWS Conﬁg
Event-driven; asynchronous invocation
Amazon Connect
Event-driven; synchronous invocation
Amazon DocumentDB
Event source mapping
Amazon DynamoDB
Event source mapping
Elastic Load Balancing 
(Application Load Balancer)
Event-driven; synchronous invocation
Services list
1113

AWS Lambda
Developer Guide
Service
Method of invocation
Amazon EventBridge 
(CloudWatch Events)
Event-driven; asynchronous invocation (event buses), 
synchronous or asynchronous invocation (pipes and schedules)
AWS IoT
Event-driven; asynchronous invocation
Amazon Kinesis
Event source mapping
Amazon Data Firehose
Event-driven; synchronous invocation
Amazon Lex
Event-driven; synchronous invocation
Amazon MQ
Event source mapping
Amazon Simple Email Service
Event-driven; asynchronous invocation
Amazon Simple Notiﬁcation 
Service
Event-driven; asynchronous invocation
Amazon Simple Queue 
Service
Event source mapping
Amazon Simple Storage 
Service (Amazon S3)
Event-driven; asynchronous invocation
Amazon Simple Storage 
Service Batch
Event-driven; synchronous invocation
Secrets Manager
Secret rotation
AWS Step Functions
Event-driven; synchronous or asynchronous invocation
Amazon VPC Lattice
Event-driven; synchronous invocation
Services list
1114

AWS Lambda
Developer Guide
Using Lambda with Apache Kafka
Lambda supports Apache Kafka as an event source. Apache Kafka is an open-source event 
streaming platform designed to handle high-throughput, real-time data pipelines and streaming 
applications. There are two main ways to use Lambda with Apache Kafka:
• the section called “MSK” – Amazon Managed Streaming for Apache Kafka (Amazon MSK) is 
a fully-managed service by AWS. Amazon MSK helps automate management of your Kafka 
infrastructure, including provisioning, patching, and scaling.
• the section called “Self-managed Apache Kafka” – In AWS terminology, a self-managed cluster 
includes non-AWS hosted Kafka clusters. For example, you can still use Lambda with a Kafka 
cluster hosted with a non-AWS cloud provider such as  Conﬂuent Cloud or Redpanda.
When deciding between Amazon MSK and self-managed Apache Kafka, consider your operational 
needs and control requirements. Amazon MSK is a better choice if you want AWS to quickly help 
you manage a scalable, production-ready Kafka setup with minimal operational overhead. It 
simpliﬁes security, monitoring, and high availability, helping you focus on application development 
rather than infrastructure management. On the other hand, self-managed Apache Kafka is better 
suited for use cases running on non-AWS hosted environments, including on-premises clusters.
Topics
• Using Lambda with Amazon MSK
• Using Lambda with self-managed Apache Kafka
• Using schema registries with Kafka event sources in Lambda
Apache Kafka
1115

AWS Lambda
Developer Guide
Using Lambda with Amazon MSK
Amazon Managed Streaming for Apache Kafka (Amazon MSK) is a fully-managed service that you 
can use to build and run applications that use Apache Kafka to process streaming data. Amazon 
MSK simpliﬁes the setup, scaling, and management of Kafka clusters. Amazon MSK also makes 
it easier to conﬁgure your application for multiple Availability Zones and for security with AWS 
Identity and Access Management (IAM).
This chapter explains how to use an Amazon MSK cluster as an event source for your Lambda 
function. The general process for integrating Amazon MSK with Lambda involves the following 
steps:
1. Cluster and network setup – First, set up your Amazon MSK cluster. This includes the correct 
networking conﬁguration to allow Lambda to access your cluster.
2. Event source mapping setup – Then, create the event source mapping resource that Lambda 
needs to securely connect your Amazon MSK cluster to your function.
3. Function and permissions setup – Finally, ensure that your function is correctly set up, and has 
the necessary permissions in its execution role.
For examples on how to set up a Lambda integration with an Amazon MSK cluster, see the section 
called “Tutorial”, Using Amazon MSK as an event source for AWS Lambda on the AWS Compute 
Blog, and  Amazon MSK Lambda Integration in the Amazon MSK Labs.
Topics
• Example event
• Conﬁguring your Amazon MSK cluster and Amazon VPC network for Lambda
• Conﬁguring Amazon MSK event sources for Lambda
• Conﬁguring Lambda execution role permissions
• Using event ﬁltering with an Amazon MSK event source
• Capturing discarded batches for an Amazon MSK event source
• Tutorial: Using an Amazon MSK event source mapping to invoke a Lambda function
MSK
1116

AWS Lambda
Developer Guide
Example event
Lambda sends the batch of messages in the event parameter when it invokes your function. The 
event payload contains an array of messages. Each array item contains details of the Amazon MSK 
topic and partition identiﬁer, together with a timestamp and a base64-encoded message.
{ 
   "eventSource":"aws:kafka", 
   "eventSourceArn":"arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2", 
   "bootstrapServers":"b-2.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092,b-1.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092", 
   "records":{ 
      "mytopic-0":[ 
         { 
            "topic":"mytopic", 
            "partition":0, 
            "offset":15, 
            "timestamp":1545084650987, 
            "timestampType":"CREATE_TIME", 
            "key":"abcDEFghiJKLmnoPQRstuVWXyz1234==", 
            "value":"SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
            "headers":[ 
               { 
                  "headerKey":[ 
                     104, 
                     101, 
                     97, 
                     100, 
                     101, 
                     114, 
                     86, 
                     97, 
                     108, 
                     117, 
                     101 
                  ] 
               } 
            ] 
         } 
      ] 
   }
MSK
1117

AWS Lambda
Developer Guide
}
Conﬁguring your Amazon MSK cluster and Amazon VPC network for Lambda
To connect your AWS Lambda function to your Amazon MSK cluster, you need to correctly 
conﬁgure your cluster and the Amazon Virtual Private Cloud (VPC) it resides in. This page describes 
how to conﬁgure your cluster and VPC. If your cluster and VPC are already conﬁgured properly, see
the section called “Conﬁgure event source” to conﬁgure the event source mapping.
Topics
• Overview of network conﬁguration requirements for Lambda and MSK integrations
• Conﬁguring a NAT gateway for an MSK event source
• Conﬁguring AWS PrivateLink endpoints for an MSK event source
Overview of network conﬁguration requirements for Lambda and MSK integrations
The networking conﬁguration required for a Lambda and MSK integration depends on the network 
architecture of your application. There are three main resources involved in this integration: the 
Amazon MSK cluster, the Lambda function, and the Lambda event source mapping. Each of these 
resources resides in a diﬀerent VPC:
• Your Amazon MSK cluster typically resides in a private subnet of a VPC that you manage.
• Your Lambda function resides in an AWS-managed VPC owned by Lambda.
• Your Lambda event source mapping resides in another AWS-managed VPC owned by Lambda, 
separate from the VPC that contains your function.
The event source mapping is the intermediary resource between the MSK cluster and the Lambda 
function. The event source mapping has two primary jobs. First, it polls your MSK cluster for new 
messages. Then, it invokes your Lambda function with those messages. Since these three resources 
are in diﬀerent VPCs, both the poll and invoke operations require cross-VPC network calls.
The network conﬁguration requirements for your event source mapping depends on whether it 
uses provisioned mode or on-demand mode, as shown in the following diagram:
MSK
1118

AWS Lambda
Developer Guide
The way that the Lambda event source mapping polls your MSK cluster for new messages is the 
same in both modes. To establish a connection between your event source mapping and your MSK 
cluster, Lambda creates a hyperplane ENI (or reuses an existing one, if available) in your private 
subnet to establish a secure connection. As illustrated in the diagram, this hyperplane ENI uses the 
subnet and security group conﬁguration of your MSK cluster, not yourLambda function.
After polling the message from the cluster, the way Lambda invokes your function is diﬀerent in 
each mode:
• In provisioned mode, Lambda automatically handles the connection between the event source 
mapping VPC and the function VPC. So, you don’t need any additional networking components 
to successfully invoke your function.
• In on-demand mode, your Lambda event source mapping invokes your function via a path 
through your customer-managed VPC. Because of this, you need to conﬁgure either a NAT 
gateway in the public subnet of your VPC, or AWS PrivateLink endpoints in the private subnet of 
the VPC that provide access to Lambda, AWS Security Token Service (STS), and optionally, AWS 
Secrets Manager. Correctly conﬁguring either one of these options allows a connection between 
your VPC and the Lambda-managed runtime VPC, which is necessary to invoke your function.
A NAT gateway allows resources in your private subnet to access the public internet. Using this 
conﬁguration means your traﬃc traverses the internet before invoking the Lambda function. AWS 
PrivateLink endpoints allow private subnets to securely connect to AWS services or other private 
VPC resources without traversing the public internet. See the section called “Conﬁguring a NAT 
gateway for an MSK event source” or the section called “Conﬁguring AWS PrivateLink endpoints for 
an MSK event source” for details on how to conﬁgure these resources.
MSK
1119

AWS Lambda
Developer Guide
So far, we’ve assumed that your MSK cluster resides in a private subnet within your VPC, which is 
the more common case. However, even if your MSK cluster is in a public subnet within your VPC, 
you must conﬁgure AWS PrivateLink endpoints to enable a secure connection. The following table 
summarizes the networking conﬁguration requirements based on how you conﬁgure your MSK 
cluster and Lambda event source mapping:
MSK cluster location (in 
customer-managed VPC)
Lambda event source 
mapping scaling mode
Required networking 
conﬁguration
Private subnet
On-demand mode
NAT gateway (in your VPC's 
public subnet), or AWS 
PrivateLink endpoints (in 
your VPC's private subnet) 
to enable access to Lambda, 
AWS STS, and optionally, 
Secrets Manager.
Public subnet
On-demand mode
AWS PrivateLink endpoints 
(in your VPC's public subnet) 
to enable access to Lambda, 
AWS STS, and optionally, 
Secrets Manager.
Private subnet
Provisioned mode
None
Public subnet
Provisioned mode
None
In addition, the security groups associated with your MSK cluster must allow traﬃc over the correct 
ports. Ensure that you have the following security group rules conﬁgured:
• Inbound rules – Allow all traﬃc on the default broker port. The port that MSK uses depends on 
the type of authentication on the cluster: 9098 for IAM authentication, 9096 for SASL/SCRAM, 
and 9094 for TLS. Alternatively, you can use a self-referencing security group rule to allow access 
from instances within the same security group.
• Outbound rules – Allow all traﬃc on port 443 for external destinations if your function needs 
to communicate with other AWS services. Alternatively, you can use a self-referencing security 
MSK
1120

AWS Lambda
Developer Guide
group rule to limit access to the broker if you don’t need to communicate with other AWS 
services.
• Amazon VPC endpoint inbound rules – If you’re using an Amazon VPC endpoint, the security 
group associated with the endpoint must allow inbound traﬃc on port 443 from the cluster’s 
security group.
Conﬁguring a NAT gateway for an MSK event source
You can conﬁgure a NAT gateway to allow your event source mapping to poll messages from your 
cluster, and invoke the function via a path through your VPC. This is required only if your event 
source mapping uses on-demand mode, and your cluster resides within a private subnet of your 
VPC. If your cluster resides in a public subnet of your VPC, or your event source mapping uses 
provisioned mode, you don’t need to conﬁgure a NAT gateway.
A NAT gateway allows resources in a private subnet to access the public internet. If you need 
private connectivity to Lambda, see the section called “Conﬁguring AWS PrivateLink endpoints for 
an MSK event source” instead.
After you conﬁgure your NAT gateway, you must conﬁgure the appropriate route tables. This 
allows traﬃc from your private subnet to route to the public internet via the NAT gateway.
MSK
1121

AWS Lambda
Developer Guide
The following steps guide you through conﬁguring a NAT gateway using the console. Repeat these 
steps as necessary for each Availability Zone (AZ).
To conﬁgure a NAT gateway and proper routing (console)
1.
Follow the steps in  Create a NAT gateway, noting the following:
• NAT gateways should always reside in a public subnet. Create NAT gateways with public 
connectivity.
• If your MSK cluster is replicated across multiple AZs, create one NAT gateway per AZ. For 
example, in each AZ, your VPC should have one private subnet containing your cluster, and 
one public subnet containing your NAT gateway. For a setup with three AZs, you’ll have three 
private subnets, three public subnets, and three NAT gateways.
2.
After you create your NAT gateway, open the Amazon VPC console and choose Route tables in 
the left menu.
MSK
1122

AWS Lambda
Developer Guide
3.
Choose Create route table.
4.
Associate this route table with the VPC that contains your MSK cluster. Optionally, enter a 
name for your route table.
5.
Choose Create route table.
6.
Choose the route table you just created.
7.
Under the Subnet associations tab, choose Edit subnet associations.
• Associate this route table with the private subnet that contains your MSK cluster.
8.
Choose Edit routes.
9.
Choose Add route:
1. For Destination, choose 0.0.0.0/0.
2. For Target, choose NAT gateway.
3. In the search box, choose the NAT gateway you created in step 1. This should be the NAT 
gateway in the same AZ as the private subnet that contains your MSK cluster (the private 
subnet that you associated with this route table in step 6).
10. Choose Save changes.
Conﬁguring AWS PrivateLink endpoints for an MSK event source
You can conﬁgure AWS PrivateLink endpoints to poll messages from your cluster, and invoke the 
function via a path through your VPC. These endpoints should allow your MSK cluster to access the 
following:
• The Lambda service
• The AWS Security Token Service (STS)
• Optionally, the AWS Secrets Manager service. This is required if the secret required for cluster 
authentication is stored in Secrets Manager.
Conﬁguring PrivateLink endpoints is required only if your event source mapping uses on-demand 
mode. If your event source mapping uses provisioned mode, Lambda establishes the required 
connections for you.
PrivateLink endpoints allow secure, private access to AWS services over AWS PrivateLink. 
Alternatively, to conﬁgure a NAT gateway to give your MSK cluster access to the public internet, see
the section called “Conﬁguring a NAT gateway for an MSK event source”.
MSK
1123

AWS Lambda
Developer Guide
After you conﬁgure your VPC endpoints, your MSK cluster should have direct and private access to 
Lambda, STS, and optionally, Secrets Manager.
The following steps guide you through conﬁguring a PrivateLink endpoint using the console. 
Repeat these steps as necessary for each endpoint (Lambda, STS, Secrets Manager).
To conﬁgure VPC PrivateLink endpoints (console)
1.
Open the Amazon VPC console and choose Endpoints in the left menu.
2.
Choose Create endpoint.
3.
Optionally, enter a name for your endpoint.
4.
For Type, choose AWS services.
5.
Under Services, start typing the name of the service. For example, to create an endpoint to 
connect to Lambda, type lambda in the search box.
MSK
1124

AWS Lambda
Developer Guide
6.
In the results, you should see the service endpoint in the current region. For example, in the 
US East (N. Virginia) region, you should see com.amazonaws.us-east-2.lambda. Select this 
service.
7.
Under Network settings, select the VPC that contains your MSK cluster.
8.
Under Subnets, select the AZs that your MSK cluster is in.
• For each AZ, under Subnet ID, choose the private subnet that contains your MSK cluster.
9.
Under Security groups, select the security groups associated with your MSK cluster.
10. Choose Create endpoint.
By default, Amazon VPC endpoints have open IAM policies that allow broad access to resources. 
Best practice is to restrict these policies to perform the needed actions using that endpoint. For 
example, for your Secrets Manager endpoint, you can modify its policy such that it allows only your 
function’s execution role to access the secret.
Example VPC endpoint policy – Secrets Manager endpoint
{ 
    "Statement": [ 
        { 
            "Action": "secretsmanager:GetSecretValue", 
            "Effect": "Allow", 
            "Principal": { 
                "AWS": [ 
                     "arn:aws::iam::123456789012:role/my-role"
                ] 
            }, 
            "Resource": "arn:aws::secretsmanager:us-west-2:123456789012:secret:my-
secret"
        } 
    ]
}
For the AWS STS and Lambda endpoints, you can restrict the calling principal to the Lambda 
service principal. However, ensure that you use "Resource": "*" in these policies.
Example VPC endpoint policy – AWS STS endpoint
{ 
MSK
1125

AWS Lambda
Developer Guide
    "Statement": [ 
        { 
            "Action": "sts:AssumeRole", 
            "Effect": "Allow", 
            "Principal": { 
                "Service": [ 
                    "lambda.amazonaws.com" 
                ] 
            }, 
            "Resource": "*" 
        } 
    ]
} 
Example VPC endpoint policy – Lambda endpoint
{ 
    "Statement": [ 
        { 
            "Action": "lambda:InvokeFunction", 
            "Effect": "Allow", 
            "Principal": { 
                "Service": [ 
                    "lambda.amazonaws.com" 
                ] 
            }, 
            "Resource": "*" 
        } 
    ]
}
Conﬁguring Amazon MSK event sources for Lambda
To use an Amazon MSK cluster as an event source for your Lambda function, you create an event 
source mapping that connects the two resources. This page describes how to create an event 
source mapping for Amazon MSK.
This page assumes that you've already properly conﬁgured your MSK cluster and the Amazon 
Virtual Private Cloud (VPC) it resides in. If you need to set up your cluster or VPC, see the section 
called “Cluster and network setup”.
Topics
MSK
1126

AWS Lambda
Developer Guide
• Using an Amazon MSK cluster as an event source
• Creating a Lambda event source mapping for an Amazon MSK event source
• Conﬁguring cluster authentication methods in Lambda
• Customizable consumer group ID in Lambda
• Polling and stream starting positions in Lambda
• Event poller scaling modes in Lambda
• Creating cross-account event source mappings in Lambda
• All Amazon MSK event source conﬁguration parameters in Lambda
Using an Amazon MSK cluster as an event source
When you add your Apache Kafka or Amazon MSK cluster as a trigger for your Lambda function, 
the cluster is used as an event source.
Lambda reads event data from the Kafka topics that you specify as Topics in a
CreateEventSourceMapping request, based on the starting position that you specify. After 
successful processing, your Kafka topic is committed to your Kafka cluster.
Lambda reads messages sequentially for each Kafka topic partition. A single Lambda payload 
can contain messages from multiple partitions. When more records are available, Lambda 
continues processing records in batches, based on the BatchSize value that you specify in a
CreateEventSourceMapping request, until your function catches up with the topic.
After Lambda processes each batch, it commits the oﬀsets of the messages in that batch. If your 
function returns an error for any of the messages in a batch, Lambda retries the whole batch of 
messages until processing succeeds or the messages expire. You can send records that fail all retry 
attempts to an on-failure destination for later processing.
Note
While Lambda functions typically have a maximum timeout limit of 15 minutes, event 
source mappings for Amazon MSK, self-managed Apache Kafka, Amazon DocumentDB, and 
Amazon MQ for ActiveMQ and RabbitMQ only support functions with maximum timeout 
limits of 14 minutes.
MSK
1127

AWS Lambda
Developer Guide
Creating a Lambda event source mapping for an Amazon MSK event source
To create an event source mapping, you can use the Lambda console, the AWS Command Line 
Interface (CLI), or an AWS SDK.
Note
When you create the event source mapping, Lambda creates a  hyperplane ENI in the 
private subnet that contains your MSK cluster, allowing Lambda to establish a secure 
connection. This hyperplane ENI allows uses the subnet and security group conﬁguration of 
your MSK cluster, not your Lambda function.
The following console steps add an Amazon MSK cluster as a trigger for your Lambda function. 
Under the hood, this creates an event source mapping resource.
To add an Amazon MSK trigger to your Lambda function (console)
1.
Open the Function page of the Lambda console.
2.
Choose the name of the Lambda function you want to add an Amazon MSK trigger to.
3.
Under Function overview, choose Add trigger.
4.
Under Trigger conﬁguration, choose MSK.
5.
To specify your Kafka cluster details, do the following:
1. For MSK cluster, select your cluster.
2. For Topic name, enter the name of the Kafka topic to consume messages from.
3. For Consumer group ID, enter the ID of a Kafka consumer group to join, if applicable. For 
more information, see the section called “Consumer group ID”.
6.
For Cluster authentication, make the necessary conﬁgurations. For more information about 
cluster authentication, see the section called “Cluster authentication”.
• Toggle on Use authentication if you want Lambda to perform authentication with your MSK 
cluster when establishing a connection. Authentication is recommended.
• If you use authentication, for Authentication method, choose the authentication method to 
use.
• If you use authentication, for Secrets Manager key, choose the Secrets Manager key that 
contains the authentication credentials needed to access your cluster.
MSK
1128

AWS Lambda
Developer Guide
7.
Under Event poller conﬁguration, make the necessary conﬁgurations.
• Choose Activate trigger to enable the trigger immediately after creation.
• Choose whether you want to Conﬁgure provisioned mode for your event source mapping. 
For more information, see the section called “Event poller scaling”.
• If you conﬁgure provisioned mode, enter a value for Minimum event pollers, a value for
Maximum event pollers, or both values.
• For Starting position, choose how you want Lambda to start reading from your stream. For 
more information, see the section called “Polling and stream positions”.
8.
Under Batching, make the necessary conﬁgurations. For more information about batching, see
the section called “Batching behavior”.
1. For Batch size, enter the maximum number of messages to receive in a single batch.
2. For Batch window, enter the maximum number of seconds that Lambda spends gathering 
records before invoking the function.
9.
Under Filtering, make the necessary conﬁgurations. For more information about ﬁltering, see
the section called “Event ﬁltering”.
• For Filter criteria, add ﬁlter criteria deﬁnitions to determine whether or not to process an 
event.
10. Under Failure handling, make the necessary conﬁgurations. For more information about 
failure handling, see the section called “On-failure destinations”.
• For On-failure destination, specify the ARN of your on-failure destination.
11. For Tags, enter the tags to associate with this event source mapping.
12. To create the trigger, choose Add.
You can also create the event source mapping using the AWS CLI with the  create-event-source-
mapping command. The following example creates an event source mapping to map the Lambda 
function my-msk-function to the AWSKafkaTopic topic, starting from the LATEST message. 
This command also uses the SourceAccessConﬁguration object to instruct Lambda to use SASL/
SCRAM authentication when connecting to the cluster.
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:cluster/my-cluster/fc2f5bdf-
fd1b-45ad-85dd-15b4a5a6247e-2 \ 
MSK
1129

AWS Lambda
Developer Guide
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function 
  --source-access-configurations '[{"Type": "SASL_SCRAM_512_AUTH","URI": 
 "arn:aws:secretsmanager:us-east-1:111122223333:secret:my-secret"}]'
If the cluster uses mTLS authentication, include a SourceAccessConﬁguration object that speciﬁes
CLIENT_CERTIFICATE_TLS_AUTH and a Secrets Manager key ARN. This is shown in the following 
command:
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:cluster/my-cluster/fc2f5bdf-
fd1b-45ad-85dd-15b4a5a6247e-2 \ 
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function 
  --source-access-configurations '[{"Type": "CLIENT_CERTIFICATE_TLS_AUTH","URI": 
 "arn:aws:secretsmanager:us-east-1:111122223333:secret:my-secret"}]'
When the cluster uses IAM authentication, you don’t need a  SourceAccessConﬁguration object. 
This is shown in the following command:
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:cluster/my-cluster/fc2f5bdf-
fd1b-45ad-85dd-15b4a5a6247e-2 \ 
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function
Conﬁguring cluster authentication methods in Lambda
Lambda needs permission to access your Amazon MSK cluster, retrieve records, and perform other 
tasks. Amazon MSK supports several ways to authenticate with your MSK cluster.
Cluster authentication methods
• Unauthenticated access
• SASL/SCRAM authentication
• Mutual TLS authentication
• IAM authentication
MSK
1130

AWS Lambda
Developer Guide
• How Lambda chooses a bootstrap broker
Unauthenticated access
If no clients access the cluster over the internet, you can use unauthenticated access.
SASL/SCRAM authentication
Lambda supports  Simple Authentication and Security Layer/Salted Challenge Response 
Authentication Mechanism (SASL/SCRAM) authentication, with the SHA-512 hash function 
and Transport Layer Security (TLS) encryption. For Lambda to connect to the cluster, store the 
authentication credentials (username and password) in a Secrets Manager secret, and reference this 
secret when conﬁguring your event source mapping.
For more information about using Secrets Manager, see Sign-in credentials authentication with 
Secrets Manager in the Amazon Managed Streaming for Apache Kafka Developer Guide.
Note
Amazon MSK doesn’t support SASL/PLAIN authentication.
Mutual TLS authentication
Mutual TLS (mTLS) provides two-way authentication between the client and the server. The client 
sends a certiﬁcate to the server for the server to verify the client. The server also sends a certiﬁcate 
to the client for the client to verify the server.
For Amazon MSK integrations with Lambda, your MSK cluster acts as the server, and Lambda acts 
as the client.
• For Lambda to verify your MSK cluster, you conﬁgure a client certiﬁcate as a secret in Secrets 
Manager, and reference this certiﬁcate in your event source mapping conﬁguration. The client 
certiﬁcate must be signed by a certiﬁcate authority (CA) in the server’s trust store.
• The MSK cluster also sends a server certiﬁcate to Lambda. The server certiﬁcate must be signed 
by a certiﬁcate authority (CA) in the AWS trust store.
Amazon MSK doesn’t support self-signed server certiﬁcates. All brokers in Amazon MSK use public 
certiﬁcates signed by Amazon Trust Services CAs, which Lambda trusts by default.
MSK
1131

AWS Lambda
Developer Guide
Conﬁguring the mTLS secret
The CLIENT_CERTIFICATE_TLS_AUTH secret requires a certiﬁcate ﬁeld and a private key ﬁeld. 
For an encrypted private key, the secret requires a private key password. Both the certiﬁcate and 
private key must be in PEM format.
Note
Lambda supports the PBES1 (but not PBES2) private key encryption algorithms.
The certiﬁcate ﬁeld must contain a list of certiﬁcates, beginning with the client certiﬁcate, followed 
by any intermediate certiﬁcates, and ending with the root certiﬁcate. Each certiﬁcate must start on 
a new line with the following structure:
-----BEGIN CERTIFICATE-----   
        <certificate contents>
-----END CERTIFICATE-----       
Secrets Manager supports secrets up to 65,536 bytes, which is enough space for long certiﬁcate 
chains.
The private key must be in PKCS #8 format, with the following structure:
-----BEGIN PRIVATE KEY-----   
         <private key contents>
-----END PRIVATE KEY-----             
For an encrypted private key, use the following structure:
-----BEGIN ENCRYPTED PRIVATE KEY-----   
          <private key contents>
-----END ENCRYPTED PRIVATE KEY-----            
The following example shows the contents of a secret for mTLS authentication using an encrypted 
private key. For an encrypted private key, you include the private key password in the secret.
{ 
 "privateKeyPassword": "testpassword", 
MSK
1132

AWS Lambda
Developer Guide
 "certificate": "-----BEGIN CERTIFICATE-----
MIIE5DCCAsygAwIBAgIRAPJdwaFaNRrytHBto0j5BA0wDQYJKoZIhvcNAQELBQAw
...
j0Lh4/+1HfgyE2KlmII36dg4IMzNjAFEBZiCRoPimO40s1cRqtFHXoal0QQbIlxk
cmUuiAii9R0=
-----END CERTIFICATE-----
-----BEGIN CERTIFICATE-----
MIIFgjCCA2qgAwIBAgIQdjNZd6uFf9hbNC5RdfmHrzANBgkqhkiG9w0BAQsFADBb
...
rQoiowbbk5wXCheYSANQIfTZ6weQTgiCHCCbuuMKNVS95FkXm0vqVD/YpXKwA/no
c8PH3PSoAaRwMMgOSA2ALJvbRz8mpg==
-----END CERTIFICATE-----", 
 "privateKey": "-----BEGIN ENCRYPTED PRIVATE KEY-----
MIIFKzBVBgkqhkiG9w0BBQ0wSDAnBgkqhkiG9w0BBQwwGgQUiAFcK5hT/X7Kjmgp
...
QrSekqF+kWzmB6nAfSzgO9IaoAaytLvNgGTckWeUkWn/V0Ck+LdGUXzAC4RxZnoQ
zp2mwJn2NYB7AZ7+imp0azDZb+8YG2aUCiyqb6PnnA==
-----END ENCRYPTED PRIVATE KEY-----"
} 
For more information about mTLS for Amazon MSK, and instructions on how to generate a 
client certiﬁcate, see Mutual TLS client authentication for Amazon MSK in the Amazon Managed 
Streaming for Apache Kafka Developer Guide.
IAM authentication
You can use AWS Identity and Access Management (IAM) to authenticate the identity of clients that 
connect to the MSK cluster. With IAM auth, Lambda relies on the permissions in your function’s
execution role to connect to the cluster, retrieve records, and perform other required actions. For 
a sample policy that contains the necessary permissions, see  Create authorization policies for the 
IAM role in the Amazon Managed Streaming for Apache Kafka Developer Guide.
If IAM auth is active on your MSK cluster, and you don’t provide a secret, Lambda automatically 
defaults to using IAM auth.
For more information about IAM authentication in Amazon MSK, see IAM access control.
How Lambda chooses a bootstrap broker
Lambda chooses a  bootstrap broker based on the authentication methods available on your 
cluster, and whether you provide a secret for authentication. If you provide a secret for mTLS or 
SASL/SCRAM, Lambda automatically chooses that auth method. If you don't provide a secret, 
MSK
1133

AWS Lambda
Developer Guide
Lambda selects the strongest auth method that's active on your cluster. The following is the order 
of priority in which Lambda selects a broker, from strongest to weakest auth:
• mTLS (secret provided for mTLS)
• SASL/SCRAM (secret provided for SASL/SCRAM)
• SASL IAM (no secret provided, and IAM auth active)
• Unauthenticated TLS (no secret provided, and IAM auth not active)
• Plaintext (no secret provided, and both IAM auth and unauthenticated TLS are not active)
Note
If Lambda can't connect to the most secure broker type, Lambda doesn't attempt to 
connect to a diﬀerent (weaker) broker type. If you want Lambda to choose a weaker broker 
type, deactivate all stronger auth methods on your cluster.
Customizable consumer group ID in Lambda
When setting up Kafka as an event source, you can specify a consumer group ID. This consumer 
group ID is an existing identiﬁer for the Kafka consumer group that you want your Lambda 
function to join. You can use this feature to seamlessly migrate any ongoing Kafka record 
processing setups from other consumers to Lambda.
Kafka distributes messages across all consumers in a consumer group. If you specify a consumer 
group ID that has other active consumers, Lambda receives only a portion of the messages from 
the Kafka topic. If you want Lambda to handle all messages in the topic, turn oﬀ any other 
consumers in that consumer group.
Additionally, if you specify a consumer group ID, and Kafka ﬁnds a valid existing consumer group 
with the same ID, Lambda ignores the StartingPosition for your event source mapping. Instead, 
Lambda begins processing records according to the committed oﬀset of the consumer group. If 
you specify a consumer group ID, and Kafka cannot ﬁnd an existing consumer group, then Lambda 
conﬁgures your event source with the speciﬁed StartingPosition.
The consumer group ID that you specify must be unique among all your Kafka event sources. After 
creating a Kafka event source mapping with the consumer group ID speciﬁed, you cannot update 
this value.
MSK
1134

AWS Lambda
Developer Guide
Polling and stream starting positions in Lambda
The  StartingPosition parameter tells Lambda when to start reading messages from your stream. 
There are three options to choose from:
• Latest – Lambda starts reading just after the most recent record in the Kafka topic.
• Trim horizon – Lambda starts reading from the last untrimmed record in the Kafka topic. This is 
also the oldest record in the topic.
• At timestamp – Lambda starts reading from a position deﬁned by a timestamp, in Unix time 
seconds. Use the  StartingPositionTimestamp parameter to specify the timestamp.
Stream polling during an event source mapping create or update is eventually consistent:
• During event source mapping creation, it may take several minutes to start polling events from 
the stream.
• During event source mapping updates, it may take up to 90 seconds to stop and restart polling 
events from the stream.
This behavior means that if you specify LATEST as the starting position for the stream, the event 
source mapping could miss events during a create or update. To ensure that no events are missed, 
specify either TRIM_HORIZON or AT_TIMESTAMP.
Event poller scaling modes in Lambda
You can choose between two modes of event poller scaling for your Kafka event source mapping:
Scaling modes
• On-demand mode (default)
• Provisioned mode
• Best practices and considerations when using provisioned mode
On-demand mode (default)
When you initially create an Amazon MSK event source, Lambda allocates a default number of 
event pollers to process all partitions in the Kafka topic. Lambda automatically scales up or down 
the number of event pollers based on message load.
MSK
1135

AWS Lambda
Developer Guide
In one-minute intervals, Lambda evaluates the oﬀset lag of all the partitions in the topic. If the 
oﬀset lag is too high, the partition is receiving messages faster than Lambda can process them. 
If necessary, Lambda adds or removes event pollers from the topic. This autoscaling process of 
adding or removing event pollers occurs within three minutes of evaluation.
If your target Lambda function is throttled, Lambda reduces the number of event pollers. This 
action reduces the workload on the function by reducing the number of messages that event 
pollers can retrieve and send to the function.
Provisioned mode
For workloads where you need to ﬁne-tune the throughput of your event source mapping, you 
can use provisioned mode. In provisioned mode, you deﬁne minimum and maximum limits for 
the amount of provisioned event pollers. These provisioned event pollers are dedicated to your 
event source mapping, and can handle unexpected message spikes through responsive autoscaling. 
We recommend that you use provisioned mode for Kafka workloads that have strict performance 
requirements.
In Lambda, an event poller is a compute unit capable of handling up to 5 MBps of throughput. 
For reference, suppose your event source produces an average payload of 1MB, and the average 
function duration is 1 sec. If the payload doesn’t undergo any transformation (such as ﬁltering), 
a single poller can support 5 MBps throughput, and 5 concurrent Lambda invocations. Using 
provisioned mode incurs additional costs. For pricing estimates, see AWS Lambda pricing.
Note
When using provisioned mode, you don't need to create AWS PrivateLink VPC endpoints or 
grant the associated permissions as part of your network conﬁguration.
In provisioned mode, the range of accepted values for the minimum number of event pollers 
(MinimumPollers) is between 1 and 200, inclusive. The range of accepted values for the 
maximum number of event pollers (MaximumPollers) is between 1 and 2,000, inclusive.
MaximumPollers must be greater than or equal to MinimumPollers. In addition, to maintain 
ordered processing within partitions, Lambda caps the MaximumPollers to the number of 
partitions in the topic.
For more details about choosing appropriate values for minimum and maximum event pollers, see
the section called “Best practices and considerations when using provisioned mode”.
MSK
1136

AWS Lambda
Developer Guide
You can conﬁgure provisioned mode for your Amazon MSK event source mapping using the 
console or the Lambda API.
To conﬁgure provisioned mode for an existing Amazon MSK event source mapping (console)
1.
Open the Functions page of the Lambda console.
2.
Choose the function with the Amazon MSK event source mapping you want to conﬁgure 
provisioned mode for.
3.
Choose Conﬁguration, then choose Triggers.
4.
Choose the Amazon MSK event source mapping that you want to conﬁgure provisioned mode 
for, then choose Edit.
5.
Under Event source mapping conﬁguration, choose  Conﬁgure provisioned mode.
• For Minimum event pollers, enter a value between 1 and 200. If you don't specify a value, 
Lambda chooses a default value of 1.
• For Maximum event pollers, enter a value between 1 and 2,000. This value must be greater 
than or equal to your value for Minimum event pollers. If you don't specify a value, Lambda 
chooses a default value of 200.
6.
Choose Save.
You can conﬁgure provisioned mode programmatically using the ProvisionedPollerConﬁg object in 
your  EventSourceMappingConﬁguration. For example, the following UpdateEventSourceMapping
CLI command conﬁgures a MinimumPollers value of 5, and a MaximumPollers value of 100.
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --provisioned-poller-config '{"MinimumPollers": 5, "MaximumPollers": 100}'
After conﬁguring provisioned mode, you can observe the usage of event pollers for your workload 
by monitoring the ProvisionedPollers metric. For more information, see the section called 
“Event source mapping metrics”.
To disable provisioned mode and return to default (on-demand) mode, you can use the following
UpdateEventSourceMapping CLI command:
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
MSK
1137

AWS Lambda
Developer Guide
    --provisioned-poller-config '{}'
Best practices and considerations when using provisioned mode
The optimal conﬁguration of minimum and maximum event pollers for your event source mapping 
depends on your application's performance requirements. We recommend that you start with the 
default minimum event pollers to baseline the performance proﬁle. Adjust your conﬁguration 
based on observed message processing patterns and your desired performance proﬁle.
For workloads with spiky traﬃc and strict performance needs, increase the minimum event pollers 
to handle sudden surges in messages. To determine the minimum event pollers required, consider 
your workload's messages per second and average payload size, and use the throughput capacity of 
a single event poller (up to 5 MBps) as a reference.
To maintain ordered processing within a partition, Lambda limits the maximum event pollers to 
the number of partitions in the topic. Additionally, the maximum event pollers your event source 
mapping can scale to depends on the function's concurrency settings.
When activating provisioned mode, update your network settings to remove AWS PrivateLink VPC 
endpoints and associated permissions.
Creating cross-account event source mappings in Lambda
You can use multi-VPC private connectivity to connect a Lambda function to a provisioned MSK 
cluster in a diﬀerent AWS account. Multi-VPC connectivity uses AWS PrivateLink, which keeps all 
traﬃc within the AWS network.
Note
You can't create cross-account event source mappings for serverless MSK clusters.
To create a cross-account event source mapping, you must ﬁrst conﬁgure multi-VPC 
connectivity for the MSK cluster. When you create the event source mapping, use the managed 
VPC connection ARN instead of the cluster ARN, as shown in the following examples. The
CreateEventSourceMapping operation also diﬀers depending on which authentication type the 
MSK cluster uses.
MSK
1138

AWS Lambda
Developer Guide
Example — Create cross-account event source mapping for cluster that uses IAM authentication
When the cluster uses IAM role-based authentication, you don't need a SourceAccessConﬁguration
object. Example:
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:vpc-connection/444455556666/
my-cluster-name/51jn98b4-0a61-46cc-b0a6-61g9a3d797d5-7 \ 
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function
Example — Create cross-account event source mapping for cluster that uses SASL/SCRAM 
authentication
If the cluster uses SASL/SCRAM authentication, you must include a SourceAccessConﬁguration
object that speciﬁes SASL_SCRAM_512_AUTH and a Secrets Manager secret ARN.
There are two ways to use secrets for cross-account Amazon MSK event source mappings with 
SASL/SCRAM authentication:
• Create a secret in the Lambda function account and sync it with the cluster secret. Create a 
rotation to keep the two secrets in sync. This option allows you to control the secret from the 
function account.
• Use the secret that's associated with the MSK cluster. This secret must allow cross-account access 
to the Lambda function account. For more information, see Permissions to AWS Secrets Manager 
secrets for users in a diﬀerent account.
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:vpc-connection/444455556666/
my-cluster-name/51jn98b4-0a61-46cc-b0a6-61g9a3d797d5-7 \ 
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function \ 
  --source-access-configurations '[{"Type": "SASL_SCRAM_512_AUTH","URI": 
 "arn:aws:secretsmanager:us-east-1:444455556666:secret:my-secret"}]'
MSK
1139

AWS Lambda
Developer Guide
Example — Create cross-account event source mapping for cluster that uses mTLS 
authentication
If the cluster uses mTLS authentication, you must include a SourceAccessConﬁguration object that 
speciﬁes CLIENT_CERTIFICATE_TLS_AUTH and a Secrets Manager secret ARN. The secret can be 
stored in the cluster account or the Lambda function account.
aws lambda create-event-source-mapping \ 
  --event-source-arn arn:aws:kafka:us-east-1:111122223333:vpc-connection/444455556666/
my-cluster-name/51jn98b4-0a61-46cc-b0a6-61g9a3d797d5-7 \ 
  --topics AWSKafkaTopic \ 
  --starting-position LATEST \ 
  --function-name my-kafka-function \ 
  --source-access-configurations '[{"Type": "CLIENT_CERTIFICATE_TLS_AUTH","URI": 
 "arn:aws:secretsmanager:us-east-1:444455556666:secret:my-secret"}]'
All Amazon MSK event source conﬁguration parameters in Lambda
All Lambda event source types share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
Amazon MSK, as shown in the following table.
Parameter
Required
Default
Notes
AmazonMan 
agedKafkaEventSour 
ceConﬁg
N
Contains the 
ConsumerGroupId 
ﬁeld, which defaults 
to a unique value.
Can set only on 
Create
BatchSize
N
100
Maximum: 10,000
DestinationConﬁg
N
N/A
the section called 
“On-failure destinati 
ons”
Enabled
N
True
EventSourceArn
Y
N/A
Can set only on 
Create
MSK
1140

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
FilterCriteria
N
N/A
Control which events 
Lambda sends to 
your function
FunctionName
Y
N/A
KMSKeyArn
N
N/A
the section called 
“Encryption of ﬁlter 
criteria”
MaximumBa 
tchingWindowInSeco 
nds
N
500 ms
Batching behavior
ProvisionedPollers 
Conﬁg
N
MinimumPollers : 
default value of 1 if 
not speciﬁed
MaximumPollers : 
default value of 200 
if not speciﬁed
the section called 
“Provisioned mode”
SourceAccessConﬁg 
urations
N
No credentials
SASL/SCRAM 
or CLIENT_CE 
RTIFICATE_TLS_AUTH 
(MutualTLS) 
authentication 
credentials for your 
event source
StartingPosition
Y
N/A
AT_TIMESTAMP, 
TRIM_HORIZON, or 
LATEST
Can set only on 
Create
MSK
1141

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
StartingPositionTi 
mestamp
N
N/A
Required if StartingP 
osition is set to 
AT_TIMESTAMP
Tags
N
N/A
the section called 
“Event source 
mapping tags”
Topics
Y
N/A
Kafka topic name
Can set only on 
Create
Conﬁguring Lambda execution role permissions
To access the Amazon MSK cluster, your function and event source mapping need permissions to 
perform various Amazon MSK API actions. Add these permissions to the function's execution role. If 
your users need access, add the required permissions to the identity policy for the user or role.
To cover all required permissions, you can attach the AWSLambdaMSKExecutionRole managed 
policy to your execution role. Alternatively, you can add each permission manually.
Topics
• Basic permissions
• Cluster access permissions
• VPC permissions
• Optional permissions
• Troubleshooting common authentication and authorization errors
Basic permissions
Your Lambda function execution role must have the following required permissions to create and 
store logs in CloudWatch Logs.
• logs:CreateLogGroup
MSK
1142

AWS Lambda
Developer Guide
• logs:CreateLogStream
• logs:PutLogEvents
Cluster access permissions
For Lambda to access your Amazon MSK cluster on your behalf, your Lambda function must have 
the following permissions in its execution role:
• kafka:DescribeCluster
• kafka:DescribeClusterV2
• kafka:GetBootstrapBrokers
• kafka:DescribeVpcConnection: Only required for cross-account event source mappings.
• kafka:ListVpcConnections: Not required in execution role, but required for an IAM principal that is 
creating a cross-account event source mapping.
You only need to add one of either  kafka:DescribeCluster or  kafka:DescribeClusterV2. For 
provisioned Amazon MSK clusters, either permission works. For serverless Amazon MSK clusters, 
you must use kafka:DescribeClusterV2.
Note
Lambda eventually plans to remove the  kafka:DescribeCluster permission from the
AWSLambdaMSKExecutionRole managed policy. If you use this policy, migrate any 
applications using kafka:DescribeCluster to use kafka:DescribeClusterV2 instead.
VPC permissions
If your Amazon MSK cluster is in a private subnet of your VPC, your Lambda function must have 
additional permissions to access your Amazon VPC resources. These include your VPC, subnets, 
security groups, and network interfaces. Your function's execution role must have the following 
permissions:
• ec2:CreateNetworkInterface
• ec2:DescribeNetworkInterfaces
• ec2:DescribeVpcs
MSK
1143

AWS Lambda
Developer Guide
• ec2:DeleteNetworkInterface
• ec2:DescribeSubnets
• ec2:DescribeSecurityGroups
Optional permissions
Your Lambda function might also need permissions to:
• Access your SCRAM secret, if you're using SASL/SCRAM authentication. This lets your function 
use a username and password to connect to Kafka.
• Describe your Secrets Manager secret, if you're using SASL/SCRAM or mTLS authentication. This 
allows your function to retrieve the credentials or certiﬁcates needed for secure connections.
• Access your AWS KMS customer-managed key, if you want to encrypt your ﬁlter criteria. This 
helps keep your message ﬁltering rules secret.
• Access your schema registry secrets, if you're using a schema registry with authentication:
• For AWS Glue Schema Registry: Your function needs glue:GetRegistry and
glue:GetSchemaVersion permissions. These allow your function to look up and use the 
message format rules stored in AWS Glue.
• For Conﬂuent Schema Registry with BASIC_AUTH or CLIENT_CERTIFICATE_TLS_AUTH: Your 
function needs secretsmanager:GetSecretValue permission for the secret containing 
the authentication credentials. This lets your function retrieve the username/password or 
certiﬁcates needed to access the Conﬂuent Schema Registry.
• For private CA certiﬁcates: Your function needs secretsmanager:GetSecretValue permission for 
the secret containing the certiﬁcate. This allows your function to verify the identity of schema 
registries that use custom certiﬁcates.
These correspond to the following required permissions:
• kafka:ListScramSecrets - Allows listing of SCRAM secrets for Kafka authentication
• secretsmanager:GetSecretValue - Enables retrieval of secrets from Secrets Manager
• kms:Decrypt - Permits decryption of encrypted data using AWS KMS
• glue:GetRegistry - Allows access to AWS Glue Schema Registry
• glue:GetSchemaVersion - Enables retrieval of speciﬁc schema versions from AWS Glue Schema 
Registry
MSK
1144

AWS Lambda
Developer Guide
Additionally, if you want to send records of failed invocations to an on-failure destination, you'll 
need the following permissions depending on the destination type:
• For Amazon SQS destinations: sqs:SendMessage - Allows sending messages to an Amazon SQS 
queue
• For Amazon SNS destinations: sns:Publish - Permits publishing messages to an Amazon SNS 
topic
• For Amazon S3 bucket destinations: s3:PutObject and s3:ListBucket - Enables writing and listing 
objects in an Amazon S3 bucket
Troubleshooting common authentication and authorization errors
If any of the permissions required to consume data from the Amazon MSK cluster are missing, 
Lambda displays one of the following error messages in the event source mapping under
LastProcessingResult. For more information about each supported authentication method, see the 
section called “Cluster authentication”.
Error messages
• Cluster failed to authorize Lambda
• SASL authentication failed
• Server failed to authenticate Lambda
• Provided certiﬁcate or private key is invalid
Cluster failed to authorize Lambda
For SASL/SCRAM or mTLS, this error indicates that the provided user doesn't have all of the 
following required Kafka access control list (ACL) permissions:
• DescribeConﬁgs Cluster
• Describe Group
• Read Group
• Describe Topic
• Read Topic
MSK
1145

AWS Lambda
Developer Guide
For IAM access control, your function's execution role is missing one or more of the permissions 
required to access the group or topic. Review the list of required permissions on this page.
When you create either Kafka ACLs or an IAM policy with the required Kafka cluster permissions, 
specify the topic and group as resources. The topic name must match the topic in the event source 
mapping. The group name must match the event source mapping's UUID.
After you add the required permissions to the execution role, it might take several minutes for the 
changes to take eﬀect.
SASL authentication failed
For SASL/SCRAM, this error indicates that the provided user name and password aren't valid.
For IAM access control, the execution role is missing the kafka-cluster:Connect permission for 
the MSK cluster. Add this permission to the role and specify the cluster's Amazon Resource Name 
(ARN) as a resource.
You might see this error occurring intermittently. The cluster rejects connections after the number 
of TCP connections exceeds the Amazon MSK service quota. Lambda backs oﬀ and retries until 
a connection is successful. After Lambda connects to the cluster and polls for records, the last 
processing result changes to OK.
Server failed to authenticate Lambda
This error indicates that the Amazon MSK Kafka brokers failed to authenticate with Lambda. This 
can occur for any of the following reasons:
• You didn't provide a client certiﬁcate for mTLS authentication.
• You provided a client certiﬁcate, but the brokers aren't conﬁgured to use mTLS.
• A client certiﬁcate isn't trusted by the brokers.
Provided certiﬁcate or private key is invalid
This error indicates that the Amazon MSK consumer couldn't use the provided certiﬁcate or 
private key. Make sure that the certiﬁcate and key use PEM format, and that the private key 
encryption uses a PBES1 algorithm. See the section called “Conﬁguring the mTLS secret” for more 
information.
MSK
1146

AWS Lambda
Developer Guide
Using event ﬁltering with an Amazon MSK event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for Amazon MSK event sources.
Note
Amazon MSK event source mappings only support ﬁltering on the value key.
Topics
• Amazon MSK event ﬁltering basics
Amazon MSK event ﬁltering basics
The following example record shows a message converted to a Base64 encoded string in the value
ﬁeld.
{ 
    "mytopic-0":[ 
        { 
            "topic":"mytopic", 
            "partition":0, 
            "offset":15, 
            "timestamp":1545084650987, 
            "timestampType":"CREATE_TIME", 
            "value":"SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
            "headers":[] 
        } 
    ]
}
Suppose your Apache Kafka producer is writing messages to your topic in the following JSON 
format.
{ 
    "device_ID": "AB1234", 
    "session":{ 
MSK
1147

AWS Lambda
Developer Guide
        "start_time": "yyyy-mm-ddThh:mm:ss", 
        "duration": 162 
    }
}
Use the value key to ﬁlter records. Suppose you wanted to ﬁlter only those records where
device_ID begins with the letters AB. The FilterCriteria object would be as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"value\" : { \"device_ID\" : [ { \"prefix\": \"AB\" } ] } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "value": { 
        "device_ID": [ { "prefix": "AB" } ] 
      }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "value" : { "device_ID" : [ { "prefix":  "AB" } ] } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:kafka:us-east-2:123456789012:cluster/my-cluster/
b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
MSK
1148

AWS Lambda
Developer Guide
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : { \"device_ID\" : 
 [ { \"prefix\":  \"AB\" } ] } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : { \"device_ID\" : 
 [ { \"prefix\":  \"AB\" } ] } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "value" : { "device_ID" : [ { "prefix":  "AB" } ] } }'
With Amazon MSK, you can also ﬁlter records where the message is a plain string. Suppose you 
want to ignore those messages where the string is "error". The FilterCriteria object would 
look as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"value\" : [ { \"anything-but\": [ \"error\" ] } ] }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "value": [ 
        { 
        "anything-but": [ "error" ] 
        } 
    ]
}
MSK
1149

AWS Lambda
Developer Guide
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "value" : [ { "anything-but": [ "error" ] } ] }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:kafka:us-east-2:123456789012:cluster/my-cluster/
b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : [ { \"anything-but\": 
 [ \"error\" ] } ] }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : [ { \"anything-but\": 
 [ \"error\" ] } ] }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "value" : [ { "anything-but": [ "error" ] } ] }'
Amazon MSK messages must be UTF-8 encoded strings, either plain strings or in JSON format. 
That's because Lambda decodes Amazon MSK byte arrays into UTF-8 before applying ﬁlter criteria. 
MSK
1150

AWS Lambda
Developer Guide
If your messages use another encoding, such as UTF-16 or ASCII, or if the message format doesn't 
match the FilterCriteria format, Lambda processes metadata ﬁlters only. The following table 
summarizes the speciﬁc behavior:
Incoming message format
Filter pattern format for 
message properties
Resulting action
Plain string
Plain string
Lambda ﬁlters based on your 
ﬁlter criteria.
Plain string
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Plain string
Valid JSON
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Plain string
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Non-UTF-8 encoded string
JSON, plain string, or no 
pattern
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Capturing discarded batches for an Amazon MSK event source
To retain records of failed event source mapping invocations, add a destination to your function's 
event source mapping. Each record sent to the destination is a JSON document containing 
metadata about the failed invocation. For Amazon S3 destinations, Lambda also sends the entire 
MSK
1151

AWS Lambda
Developer Guide
invocation record along with the metadata. You can conﬁgure any Amazon SNS topic, Amazon SQS 
queue, or S3 bucket as a destination.
With Amazon S3 destinations, you can use the Amazon S3 Event Notiﬁcations feature to receive 
notiﬁcations when objects are uploaded to your destination S3 bucket. You can also conﬁgure S3 
Event Notiﬁcations to invoke another Lambda function to perform automated processing on failed 
batches.
Your execution role must have permissions for the destination:
• For SQS destinations: sqs:SendMessage
• For SNS destinations: sns:Publish
• For S3 bucket destinations:  s3:PutObject and s3:ListBucket
You must deploy a VPC endpoint for your on-failure destination service inside your Amazon MSK 
cluster VPC.
Additionally, if you conﬁgured a KMS key on your destination, Lambda needs the following 
permissions depending on the destination type:
• If you've enabled encryption with your own KMS key for an S3 destination, kms:GenerateDataKey
is required. If the KMS key and S3 bucket destination are in a diﬀerent account from your 
Lambda function and execution role, conﬁgure the KMS key to trust the execution role to allow 
kms:GenerateDataKey.
• If you've enabled encryption with your own KMS key for SQS destination, kms:Decrypt
and kms:GenerateDataKey are required. If the KMS key and SQS queue destination are in a 
diﬀerent account from your Lambda function and execution role, conﬁgure the KMS key to 
trust the execution role to allow kms:Decrypt, kms:GenerateDataKey, kms:DescribeKey, and
kms:ReEncrypt.
• If you've enabled encryption with your own KMS key for SNS destination, kms:Decrypt
and kms:GenerateDataKey are required. If the KMS key and SNS topic destination are in a 
diﬀerent account from your Lambda function and execution role, conﬁgure the KMS key to 
trust the execution role to allow kms:Decrypt, kms:GenerateDataKey, kms:DescribeKey, and
kms:ReEncrypt.
Conﬁguring on-failure destinations for an Amazon MSK event source mapping
To conﬁgure an on-failure destination using the console, follow these steps:
MSK
1152

AWS Lambda
Developer Guide
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Under Function overview, choose Add destination.
4.
For Source, choose Event source mapping invocation.
5.
For Event source mapping, choose an event source that's conﬁgured for this function.
6.
For Condition, select On failure. For event source mapping invocations, this is the only 
accepted condition.
7.
For Destination type, choose the destination type that Lambda sends invocation records to.
8.
For Destination, choose a resource.
9.
Choose Save.
You can also conﬁgure an on-failure destination using the AWS CLI. For example, the following
create-event-source-mapping command adds an event source mapping with an SQS on-failure 
destination to MyFunction:
aws lambda create-event-source-mapping \
--function-name "MyFunction" \
--event-source-arn arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2 \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sqs:us-
east-1:123456789012:dest-queue"}}'
The following update-event-source-mapping command adds an S3 on-failure destination to the 
event source associated with the input uuid:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--destination-config '{"OnFailure": {"Destination": "arn:aws:s3:::dest-bucket"}}'
To remove a destination, supply an empty string as the argument to the destination-config
parameter:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--destination-config '{"OnFailure": {"Destination": ""}}'
MSK
1153

AWS Lambda
Developer Guide
Security best practices for Amazon S3 destinations
Deleting an S3 bucket that's conﬁgured as a destination without removing the destination from 
your function's conﬁguration can create a security risk. If another user knows your destination 
bucket's name, they can recreate the bucket in their AWS account. Records of failed invocations will 
be sent to their bucket, potentially exposing data from your function.
Warning
To ensure that invocation records from your function can't be sent to an S3 bucket 
in another AWS account, add a condition to your function's execution role that limits
s3:PutObject permissions to buckets in your account.
The following example shows an IAM policy that limits your function's s3:PutObject permissions 
to buckets in your account. This policy also gives Lambda the s3:ListBucket permission it needs 
to use an S3 bucket as a destination.
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Sid": "S3BucketResourceAccountWrite", 
            "Effect": "Allow", 
            "Action": [ 
                "s3:PutObject", 
                "s3:ListBucket" 
            ], 
            "Resource": [ 
                "arn:aws:s3:::*/*", 
                "arn:aws:s3:::*" 
            ], 
            "Condition": { 
                "StringEquals": { 
                    "s3:ResourceAccount": "111122223333"
                } 
            } 
        } 
    ]
}
MSK
1154

AWS Lambda
Developer Guide
To add a permissions policy to your funcion's execution role using the AWS Management Console 
or AWS CLI, refer to the instructions in the following procedures:
Console
To add a permissions policy to a function's execution role (console)
1.
Open the Functions page of the Lambda console.
2.
Select the Lambda function whose execution role you want to modify.
3.
In the Conﬁguration tab, select Permissions.
4.
In the Execution role tab, select your function's Role name to open the role's IAM console 
page.
5.
Add a permissions policy to the role by doing the following:
a.
In the Permissions policies pane, choose Add permissions and select Create inline 
policy.
b.
In Policy editor, select JSON.
c.
Paste the policy you want to add into the editor (replacing the existing JSON), and 
then choose Next.
d.
Under Policy details, enter a Policy name.
e.
Choose Create policy.
AWS CLI
To add a permissions policy to a function's execution role (CLI)
1.
Create a JSON policy document with the required permissions and save it in a local 
directory.
2.
Use the IAM put-role-policy CLI command to add the permissions to your function's 
execution role. Run the following command from the directory you saved your JSON policy 
document in and replace the role name, policy name, and policy document with your own 
values.
aws iam put-role-policy \
--role-name my_lambda_role \
--policy-name LambdaS3DestinationPolicy \
--policy-document file://my_policy.json
MSK
1155

AWS Lambda
Developer Guide
SNS and SQS example invocation record
The following example shows what Lambda sends to an SNS topic or SQS queue destination for 
a failed Kafka event source invocation. Each of the keys under recordsInfo contains both the 
Kafka topic and partition, separated by a hyphen. For example, for the key "Topic-0", Topic is 
the Kafka topic, and 0 is the partition. For each topic and partition, you can use the oﬀsets and 
timestamp data to ﬁnd the original invocation records.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-1:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted" | "MaximumPayloadSizeExceeded", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { // null if record is MaximumPayloadSizeExceeded 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KafkaBatchInfo": { 
        "batchSize": 500, 
        "eventSourceArn": "arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2", 
        "bootstrapServers": "...", 
        "payloadSize": 2039086, // In bytes 
        "recordsInfo": { 
            "Topic-0": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            }, 
            "Topic-1": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
MSK
1156

AWS Lambda
Developer Guide
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            } 
        } 
    }
}
S3 destination example invocation record
For S3 destinations, Lambda sends the entire invocation record along with the metadata to the 
destination. The following example shows that Lambda sends to an S3 bucket destination for a 
failed Kafka event source invocation. In addition to all of the ﬁelds from the previous example for 
SQS and SNS destinations, the payload ﬁeld contains the original invocation record as an escaped 
JSON string.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-1:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted" | "MaximumPayloadSizeExceeded", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { // null if record is MaximumPayloadSizeExceeded 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KafkaBatchInfo": { 
        "batchSize": 500, 
        "eventSourceArn": "arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2", 
        "bootstrapServers": "...", 
        "payloadSize": 2039086, // In bytes 
        "recordsInfo": { 
            "Topic-0": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            }, 
MSK
1157

AWS Lambda
Developer Guide
            "Topic-1": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            } 
        } 
    }, 
    "payload": "<Whole Event>" // Only available in S3
}
Tip
We recommend enabling S3 versioning on your destination bucket.
Tutorial: Using an Amazon MSK event source mapping to invoke a Lambda 
function
In this tutorial, you will perform the following:
• Create a Lambda function in the same AWS account as an existing Amazon MSK cluster.
• Conﬁgure networking and authentication for Lambda to communicate with Amazon MSK.
• Set up a Lambda Amazon MSK event source mapping, which runs your Lambda function when 
events show up in the topic.
After you are ﬁnished with these steps, when events are sent to Amazon MSK, you will be able to 
set up a Lambda function to process those events automatically with your own custom Lambda 
code.
What can you do with this feature?
Example solution: Use an MSK event source mapping to deliver live scores to your customers.
Consider the following scenario: Your company hosts a web application where your customers can 
view information about live events, such as sports games. Information updates from the game are 
provided to your team through a Kafka topic on Amazon MSK. You want to design a solution that 
MSK
1158

AWS Lambda
Developer Guide
consumes updates from the MSK topic to provide an updated view of the live event to customers 
inside an application you develop. You have decided on the following design approach: Your client 
applications will communicate with a serverless backend hosted in AWS. Clients will connect over 
websocket sessions using the Amazon API Gateway WebSocket API.
In this solution, you need a component that reads MSK events, performs some custom logic to 
prepare those events for the application layer and then forwards that information to the API 
Gateway API. You can implement this component with AWS Lambda, by providing your custom 
logic in a Lambda function, then calling it with a AWS Lambda Amazon MSK event source mapping.
For more information about implementing solutions using the Amazon API Gateway WebSocket 
API, see WebSocket API tutorials in the API Gateway documentation.
Prerequisites
An AWS account with the following preconﬁgured resources:
To fulﬁll these prerequisites, we recommend following Getting started using Amazon MSK in 
the Amazon MSK documentation.
• An Amazon MSK cluster. See Create an Amazon MSK cluster in Getting started using Amazon 
MSK.
• The following conﬁguration:
• Ensure IAM role-based authentication is Enabled in your cluster security settings. This 
improves your security by limiting your Lambda function to only access the Amazon MSK 
resources needed. This is enabled by default on new Amazon MSK clusters.
• Ensure Public access is oﬀ in your cluster networking settings. Restricting your Amazon MSK 
cluster's access to the internet improves your security by limiting how many intermediaries 
handle your data. This is enabled by default on new Amazon MSK clusters.
• A Kafka topic in your Amazon MSK cluster to use for this solution. See Create a topic in Getting 
started using Amazon MSK.
• A Kafka admin host set up to retrieve information from your Kafka cluster and send Kafka events 
to your topic for testing, such as an Amazon EC2 instance with the Kafka admin CLI and Amazon 
MSK IAM library installed. See Create a client machine in Getting started using Amazon MSK.
Once you have set up these resources, gather the following information from your AWS account to 
conﬁrm that you are ready to continue.
MSK
1159

AWS Lambda
Developer Guide
• The name of your Amazon MSK cluster. You can ﬁnd this information in the Amazon MSK 
console.
• The cluster UUID, part of the ARN for your Amazon MSK cluster, which you can ﬁnd in 
the Amazon MSK console. Follow the procedures in Listing clusters in the Amazon MSK 
documentation to ﬁnd this information.
• The security groups associated with your Amazon MSK cluster. You can ﬁnd this 
information in the Amazon MSK console. In the following steps, refer to these as your
clusterSecurityGroups.
• The id of the Amazon VPC containing your Amazon MSK cluster. You can ﬁnd this information by 
identifying subnets associated with your Amazon MSK cluster in the Amazon MSK console, then 
identifying the Amazon VPC associated with the subnet in the Amazon VPC Console.
• The name of the Kafka topic used in your solution. You can ﬁnd this information by calling 
your Amazon MSK cluster with the Kafka topics CLI from your Kafka admin host. For more 
information about the topics CLI, see Adding and removing topics in the Kafka documentation.
• The name of a consumer group for your Kafka topic, suitable for use by your Lambda function. 
This group can be created automatically by Lambda, so you don't need to create it with the Kafka 
CLI. If you do need to manage your consumer groups, to learn more about the consumer-groups 
CLI, see Managing Consumer Groups in the Kafka documentation.
The following permissions in your AWS account:
• Permission to create and manage a Lambda function.
• Permission to create IAM policies and associate them with your Lambda function.
• Permission to create Amazon VPC endpoints and alter networking conﬁguration in the Amazon 
VPC hosting your Amazon MSK cluster.
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
MSK
1160

AWS Lambda
Developer Guide
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Conﬁgure network connectivity for Lambda to communicate with Amazon MSK
Use AWS PrivateLink to connect Lambda and Amazon MSK. You can do so by creating interface 
Amazon VPC endpoints in the Amazon VPC console. For more information about networking 
conﬁguration, see the section called “Cluster and network setup”.
When a Amazon MSK event source mapping runs on the behalf of a Lambda function, it 
assumes the Lambda function’s execution role. This IAM role authorizes the mapping to access 
resources secured by IAM, such as your Amazon MSK cluster. Although the components share an 
execution role, the Amazon MSK mapping and your Lambda function have separate connectivity 
requirements for their respective tasks, as shown in the following diagram.
MSK
1161

AWS Lambda
Developer Guide
Your event source mapping belongs to your Amazon MSK cluster security group. In this networking 
step, create Amazon VPC endpoints from your Amazon MSK cluster VPC to connect the event 
source mapping to the Lambda and STS services. Secure these endpoints to accept traﬃc from 
your Amazon MSK cluster security group. Then, adjust the Amazon MSK cluster security groups to 
allow the event source mapping to communicate with the Amazon MSK cluster.
You can conﬁgure the following steps using the AWS Management Console.
To conﬁgure interface Amazon VPC endpoints to connect Lambda and Amazon MSK
1.
Create a security group for your interface Amazon VPC endpoints, endpointSecurityGroup, 
that allows inbound TCP traﬃc on 443 from clusterSecurityGroups. Follow the procedure 
in Create a security group in the Amazon EC2 documentation to create a security group. Then, 
follow the procedure in Add rules to a security group in the Amazon EC2 documentation to 
add appropriate rules.
Create a security group with the following information:
MSK
1162

AWS Lambda
Developer Guide
When adding your inbound rules, create a rule for each security group in
clusterSecurityGroups. For each rule:
• For Type, select HTTPS.
• For Source, select one of clusterSecurityGroups.
2.
Create an endpoint connecting the Lambda service to the Amazon VPC containing your 
Amazon MSK cluster. Follow the procedure in Create an interface endpoint.
Create an interface endpoint with the following information:
• For Service name, select com.amazonaws.regionName.lambda, where regionName
hosts your Lambda function.
• For VPC, select the Amazon VPC containing your Amazon MSK cluster.
• For Security groups, select endpointSecurityGroup, which you created earlier.
• For Subnets, select the subnets that host your Amazon MSK cluster.
• For Policy, provide the following policy document, which secures the endpoint for use by 
the Lambda service principal for the lambda:InvokeFunction action.
{ 
    "Statement": [ 
        { 
            "Action": "lambda:InvokeFunction", 
            "Effect": "Allow", 
            "Principal": { 
                "Service": [ 
                    "lambda.amazonaws.com" 
                ] 
            }, 
            "Resource": "*" 
        } 
    ]
}
• Ensure Enable DNS name remains set.
3.
Create an endpoint connecting the AWS STS service to the Amazon VPC containing your 
Amazon MSK cluster. Follow the procedure in Create an interface endpoint.
Create an interface endpoint with the following information:
MSK
1163

AWS Lambda
Developer Guide
• For Service name, select AWS STS.
• For VPC, select the Amazon VPC containing your Amazon MSK cluster.
• For Security groups, select endpointSecurityGroup.
• For Subnets, select the subnets that host your Amazon MSK cluster.
• For Policy, provide the following policy document, which secures the endpoint for use by 
the Lambda service principal for the sts:AssumeRole action.
{ 
    "Statement": [ 
        { 
            "Action": "sts:AssumeRole", 
            "Effect": "Allow", 
            "Principal": { 
                "Service": [ 
                    "lambda.amazonaws.com" 
                ] 
            }, 
            "Resource": "*" 
        } 
    ]
}
• Ensure Enable DNS name remains set.
4.
For each security group associated with your Amazon MSK cluster, that is, in
clusterSecurityGroups, allow the following:
• Allow all inbound and outbound TCP traﬃc on 9098 to all of clusterSecurityGroups, 
including within itself.
• Allow all outbound TCP traﬃc on 443.
Some of this traﬃc is allowed by default security group rules, so if your cluster is attached to 
a single security group, and that group has default rules, additional rules are not necessary. 
To adjust security group rules, follow the procedures in Add rules to a security group in the 
Amazon EC2 documentation.
Add rules to your security groups with the following information:
• For each inbound rule or outbound rule for port 9098, provide
MSK
1164

AWS Lambda
Developer Guide
• For Type, select Custom TCP.
• For Port range, provide 9098.
• For Source, provide one of clusterSecurityGroups.
• For each inbound rule for port 443, for Type, select HTTPS.
Create an IAM role for Lambda to read from your Amazon MSK topic
Identify the auth requirements for Lambda to read from your Amazon MSK topic, then deﬁne them 
in a policy. Create a role, lambdaAuthRole, that authorizes Lambda to use those permissions. 
Authorize actions on your Amazon MSK cluster using kafka-cluster IAM actions. Then, 
authorize Lambda to perform Amazon MSK kafka and Amazon EC2 actions needed to discover 
and connect to your Amazon MSK cluster, as well as CloudWatch actions so Lambda can log what it 
has done.
To describe the auth requirements for Lambda to read from Amazon MSK
1.
Write an IAM policy document (a JSON document), clusterAuthPolicy, that allows Lambda 
to read from your Kafka topic in your Amazon MSK cluster using your Kafka consumer group. 
Lambda requires a Kafka consumer group to be set when reading.
Alter the following template to align with your prerequisites:
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "kafka-cluster:Connect", 
                "kafka-cluster:DescribeGroup", 
                "kafka-cluster:AlterGroup", 
                "kafka-cluster:DescribeTopic", 
                "kafka-cluster:ReadData", 
                "kafka-cluster:DescribeClusterDynamicConfiguration" 
            ], 
            "Resource": [ 
MSK
1165

AWS Lambda
Developer Guide
                "arn:aws:kafka:region:account-
id:cluster/mskClusterName/cluster-uuid", 
                "arn:aws:kafka:region:account-
id:topic/mskClusterName/cluster-uuid/mskTopicName", 
                "arn:aws:kafka:region:account-
id:group/mskClusterName/cluster-uuid/mskGroupName" 
            ] 
        } 
    ]
}        
For more information, consult the section called “Conﬁgure permissions”. When writing your 
policy:
• For region and account-id, provide those that host your Amazon MSK cluster.
• For mskClusterName, provide the name of your Amazon MSK cluster.
• For cluster-uuid, provide the UUID in the ARN for your Amazon MSK cluster.
• For mskTopicName, provide the name of your Kafka topic.
• For mskGroupName, provide the name of your Kafka consumer group.
2.
Identify the Amazon MSK, Amazon EC2 and CloudWatch permissions required for Lambda to 
discover and connect your Amazon MSK cluster, and log those events.
The AWSLambdaMSKExecutionRole managed policy permissively deﬁnes the required 
permissions. Use it in the following steps.
In a production environment, assess AWSLambdaMSKExecutionRole to restrict your 
execution role policy based on the principle of least privilege, then write a policy for your role 
that replaces this managed policy.
For details about the IAM policy language, see the IAM documentation.
Now that you have written your policy document, create an IAM policy so you can attach it to your 
role. You can do this using the console with the following procedure.
To create an IAM policy from your policy document
1.
Sign in to the AWS Management Console and open the IAM console at https:// 
console.aws.amazon.com/iam/.
MSK
1166

AWS Lambda
Developer Guide
2.
In the navigation pane on the left, choose Policies.
3.
Choose Create policy.
4.
In the Policy editor section, choose the JSON option.
5.
Paste clusterAuthPolicy.
6.
When you are ﬁnished adding permissions to the policy, choose Next.
7.
On the Review and create page, type a Policy Name and a Description (optional) for the 
policy that you are creating. Review Permissions deﬁned in this policy to see the permissions 
that are granted by your policy.
8.
Choose Create policy to save your new policy.
For more information, see Creating IAM policies in the IAM documentation.
Now that you have appropriate IAM policies, create a role and attach them to it. You can do this 
using the console with the following procedure.
To create an execution role in the IAM console
1.
Open the Roles page in the IAM console.
2.
Choose Create role.
3.
Under Trusted entity type, choose AWS service.
4.
Under Use case, choose Lambda.
5.
Choose Next.
6.
Select the following policies:
• clusterAuthPolicy
• AWSLambdaMSKExecutionRole
7.
Choose Next.
8.
For Role name, enter lambdaAuthRole and then choose Create role.
For more information, see the section called “Execution role (permissions for functions to access 
other resources)”.
MSK
1167

AWS Lambda
Developer Guide
Create a Lambda function to read from your Amazon MSK topic
Create a Lambda function conﬁgured to use your IAM role. You can create your Lambda function 
using the console.
To create a Lambda function using your auth conﬁguration
1.
Open the Lambda console and select Create function from the header.
2.
Select Author from scratch.
3.
For Function name, provide an appropriate name of your choice.
4.
For Runtime, choose the Latest supported version of Node.js to use the code provided in 
this tutorial.
5.
Choose Change default execution role.
6.
Select Use an existing role.
7.
For Existing role, select lambdaAuthRole.
In a production environment, you usually need to add further policies to the execution role for 
your Lambda function to meaningfully process your Amazon MSK events. For more information on 
adding policies to your role, see Add or remove identity permissions in the IAM documentation.
Create an event source mapping to your Lambda function
Your Amazon MSK event source mapping provides the Lambda service the information necessary 
to invoke your Lambda when appropriate Amazon MSK events occur. You can create a Amazon 
MSK mapping using the console. Create a Lambda trigger, then the event source mapping is 
automatically set up.
To create a Lambda trigger (and event source mapping)
1.
Navigate to your Lambda function's overview page.
2.
In the function overview section, choose Add trigger on the bottom left.
3.
In the Select a source dropdown, select Amazon MSK.
4.
Don't set authentication.
5.
For MSK cluster, select your cluster's name.
6.
For Batch size, enter 1. This step makes this feature easier to test, and is not an ideal value in 
production.
MSK
1168

AWS Lambda
Developer Guide
7.
For Topic name, provide the name of your Kafka topic.
8.
For Consumer group ID, provide the id of your Kafka consumer group.
Update your Lambda function to read your streaming data
Lambda provides information about Kafka events through the event method parameter. For an 
example structure of a Amazon MSK event, see the section called “ Example event”. After you 
understand how to interpret Lambda forwarded Amazon MSK events, you can alter your Lambda 
function code to use the information they provide.
Provide the following code to your Lambda function to log the contents of a Lambda Amazon MSK 
event for testing purposes:
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using .NET.
using System.Text;
using Amazon.Lambda.Core;
using Amazon.Lambda.KafkaEvents;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace MSKLambda;
public class Function
{ 
     
     
MSK
1169

AWS Lambda
Developer Guide
    /// <param name="input">The event for the Lambda function handler to 
 process.</param> 
    /// <param name="context">The ILambdaContext that provides methods for 
 logging and describing the Lambda environment.</param> 
    /// <returns></returns> 
    public void FunctionHandler(KafkaEvent evnt, ILambdaContext context) 
    { 
        foreach (var record in evnt.Records) 
        { 
            Console.WriteLine("Key:" + record.Key);  
            foreach (var eventRecord in record.Value) 
            { 
                var valueBytes = eventRecord.Value.ToArray();     
                var valueText = Encoding.UTF8.GetString(valueBytes); 
                 
                Console.WriteLine("Message:" + valueText); 
            } 
        } 
    } 
     
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using Go.
package main
import ( 
 "encoding/base64" 
MSK
1170

AWS Lambda
Developer Guide
 "fmt" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(event events.KafkaEvent) { 
 for key, records := range event.Records { 
  fmt.Println("Key:", key) 
  for _, record := range records { 
   fmt.Println("Record:", record) 
   decodedValue, _ := base64.StdEncoding.DecodeString(record.Value) 
   message := string(decodedValue) 
   fmt.Println("Message:", message) 
  } 
 }
}
func main() { 
 lambda.Start(handler)
}
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using Java.
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.KafkaEvent;
import com.amazonaws.services.lambda.runtime.events.KafkaEvent.KafkaEventRecord;
MSK
1171

AWS Lambda
Developer Guide
import java.util.Base64;
import java.util.Map;
public class Example implements RequestHandler<KafkaEvent, Void> { 
    @Override 
    public Void handleRequest(KafkaEvent event, Context context) { 
        for (Map.Entry<String, java.util.List<KafkaEventRecord>> entry : 
 event.getRecords().entrySet()) { 
            String key = entry.getKey(); 
            System.out.println("Key: " + key); 
            for (KafkaEventRecord record : entry.getValue()) { 
                System.out.println("Record: " + record); 
                byte[] value = Base64.getDecoder().decode(record.getValue()); 
                String message = new String(value); 
                System.out.println("Message: " + message); 
            } 
        } 
        return null; 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using JavaScript.
exports.handler = async (event) => { 
    // Iterate through keys 
    for (let key in event.records) { 
MSK
1172

AWS Lambda
Developer Guide
      console.log('Key: ', key) 
      // Iterate through records 
      event.records[key].map((record) => { 
        console.log('Record: ', record) 
        // Decode base64 
        const msg = Buffer.from(record.value, 'base64').toString() 
        console.log('Message:', msg) 
      })  
    }
}
Consuming an Amazon MSK event with Lambda using TypeScript.
import { MSKEvent, Context } from "aws-lambda";
import { Buffer } from "buffer";
import { Logger } from "@aws-lambda-powertools/logger";
const logger = new Logger({ 
  logLevel: "INFO", 
  serviceName: "msk-handler-sample",
});
export const handler = async ( 
  event: MSKEvent, 
  context: Context
): Promise<void> => { 
  for (const [topic, topicRecords] of Object.entries(event.records)) { 
    logger.info(`Processing key: ${topic}`); 
    // Process each record in the partition 
    for (const record of topicRecords) { 
      try { 
        // Decode the message value from base64 
        const decodedMessage = Buffer.from(record.value, 'base64').toString(); 
        logger.info({ 
          message: decodedMessage 
        }); 
      } 
      catch (error) { 
        logger.error('Error processing event', { error }); 
        throw error; 
      } 
MSK
1173

AWS Lambda
Developer Guide
    }; 
  }
}
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using PHP.
<?php
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
// using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\Kafka\KafkaEvent;
use Bref\Event\Handler as StdHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler implements StdHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
MSK
1174

AWS Lambda
Developer Guide
    public function handle(mixed $event, Context $context): void 
    { 
        $kafkaEvent = new KafkaEvent($event); 
        $this->logger->info("Processing records"); 
        $records = $kafkaEvent->getRecords(); 
        foreach ($records as $record) { 
            try { 
                $key = $record->getKey(); 
                $this->logger->info("Key: $key"); 
                $values = $record->getValue(); 
                $this->logger->info(json_encode($values)); 
                foreach ($values as $value) { 
                    $this->logger->info("Value: $value"); 
                } 
                 
            } catch (Exception $e) { 
                $this->logger->error($e->getMessage()); 
            } 
        } 
        $totalRecords = count($records); 
        $this->logger->info("Successfully processed $totalRecords records"); 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using Python.
MSK
1175

AWS Lambda
Developer Guide
import base64
def lambda_handler(event, context): 
    # Iterate through keys 
    for key in event['records']: 
        print('Key:', key) 
        # Iterate through records 
        for record in event['records'][key]: 
            print('Record:', record) 
            # Decode base64 
            msg = base64.b64decode(record['value']).decode('utf-8') 
            print('Message:', msg)
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using Ruby.
require 'base64'
def lambda_handler(event:, context:) 
  # Iterate through keys 
  event['records'].each do |key, records| 
    puts "Key: #{key}" 
    # Iterate through records 
    records.each do |record| 
      puts "Record: #{record}" 
      # Decode base64 
      msg = Base64.decode64(record['value']) 
      puts "Message: #{msg}" 
MSK
1176

AWS Lambda
Developer Guide
    end 
  end
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Amazon MSK event with Lambda using Rust.
use aws_lambda_events::event::kafka::KafkaEvent;
use lambda_runtime::{run, service_fn, tracing, Error, LambdaEvent};
use base64::prelude::*;
use serde_json::{Value};
use tracing::{info};
/// Pre-Requisites:
/// 1. Install Cargo Lambda - see https://www.cargo-lambda.info/guide/getting-
started.html
/// 2. Add packages tracing, tracing-subscriber, serde_json, base64
///
/// This is the main body for the function.
/// Write your code inside it.
/// There are some code example in the following URLs:
/// - https://github.com/awslabs/aws-lambda-rust-runtime/tree/main/examples
/// - https://github.com/aws-samples/serverless-rust-demo/
async fn function_handler(event: LambdaEvent<KafkaEvent>) -> Result<Value, Error> 
 { 
    let payload = event.payload.records; 
    for (_name, records) in payload.iter() { 
        for record in records { 
MSK
1177

AWS Lambda
Developer Guide
         let record_text = record.value.as_ref().ok_or("Value is None")?; 
         info!("Record: {}", &record_text); 
         // perform Base64 decoding 
         let record_bytes = BASE64_STANDARD.decode(record_text)?; 
         let message = std::str::from_utf8(&record_bytes)?; 
          
         info!("Message: {}", message); 
        } 
    } 
    Ok(().into())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    // required to enable CloudWatch error logging by the runtime 
    tracing::init_default_subscriber(); 
    info!("Setup CW subscriber!"); 
    run(service_fn(function_handler)).await
}
You can provide function code to your Lambda using the console.
To update function code using the console code editor
1.
Open the Functions page of the Lambda console and select your function.
2.
Select the Code tab.
3.
In the Code source pane, select your source code ﬁle and edit it in the integrated code editor.
4.
In the DEPLOY section, choose Deploy to update your function's code:
MSK
1178

AWS Lambda
Developer Guide
Test your Lambda function to verify it is connected to your Amazon MSK topic
You can now verify whether or not your Lambda is being invoked by the event source by inspecting 
CloudWatch event logs.
To verify whether your Lambda function is being invoked
1.
Use your Kafka admin host to generate Kafka events using the kafka-console-producer
CLI. For more information, see Write some events into the topic in the Kafka documentation. 
Send enough events to ﬁll up the batch deﬁned by batch size for your event source mapping 
deﬁned in the previous step, or Lambda will wait for more information to invoke.
2.
If your function runs, Lambda writes what happened to CloudWatch. In the console, navigate 
to your Lambda function's detail page.
3.
Select the Conﬁguration tab.
4.
From the sidebar, select Monitoring and operations tools.
5.
Identify the CloudWatch log group under Logging conﬁguration. The log group should start 
with /aws/lambda. Choose the link to the log group.
6.
In the CloudWatch console, inspect the Log events for the log events Lambda has sent to the 
log stream. Identify if there are log events containing the message from your Kafka event, as 
in the following image. If there are, you have successfully connected a Lambda function to 
Amazon MSK with a Lambda event source mapping.
MSK
1179

AWS Lambda
Developer Guide
Using Lambda with self-managed Apache Kafka
This topic describes how to use Lambda with a self-managed Kafka cluster. In AWS terminology, 
a self-managed cluster includes non-AWS hosted Kafka clusters. For example, you can host your 
Kafka cluster with a cloud provider such as Conﬂuent Cloud.
Apache Kafka as an event source operates similarly to using Amazon Simple Queue Service 
(Amazon SQS) or Amazon Kinesis. Lambda internally polls for new messages from the event 
source and then synchronously invokes the target Lambda function. Lambda reads the messages 
in batches and provides these to your function as an event payload. The maximum batch size is 
conﬁgurable (the default is 100 messages). For more information, see the section called “Batching 
behavior”.
To optimize the throughput of your self-managed Apache Kafka event source mapping, conﬁgure 
provisioned mode. In provisioned mode, you can deﬁne the minimum and maximum number of 
event pollers allocated to your event source mapping. This can improve the ability of your event 
source mapping to handle unexpected message spikes. For more information, see provisioned 
mode.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
For Kafka-based event sources, Lambda supports processing control parameters, such as batching 
windows and batch size. For more information, see Batching behavior.
For an example of how to use self-managed Kafka as an event source, see Using self-hosted 
Apache Kafka as an event source for AWS Lambda on the AWS Compute Blog.
Topics
• Example event
• Conﬁguring self-managed Apache Kafka event sources for Lambda
• Processing self-managed Apache Kafka messages with Lambda
• Using event ﬁltering with a self-managed Apache Kafka event source
Self-managed Apache Kafka
1180

AWS Lambda
Developer Guide
• Capturing discarded batches for a self-managed Apache Kafka event source
• Troubleshooting self-managed Apache Kafka event source mapping errors
Example event
Lambda sends the batch of messages in the event parameter when it invokes your Lambda 
function. The event payload contains an array of messages. Each array item contains details of 
the Kafka topic and Kafka partition identiﬁer, together with a timestamp and a base64-encoded 
message.
{ 
   "eventSource": "SelfManagedKafka", 
   "bootstrapServers":"b-2.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092,b-1.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092", 
   "records":{ 
      "mytopic-0":[ 
         { 
            "topic":"mytopic", 
            "partition":0, 
            "offset":15, 
            "timestamp":1545084650987, 
            "timestampType":"CREATE_TIME", 
            "key":"abcDEFghiJKLmnoPQRstuVWXyz1234==", 
            "value":"SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
            "headers":[ 
               { 
                  "headerKey":[ 
                     104, 
                     101, 
                     97, 
                     100, 
                     101, 
                     114, 
                     86, 
                     97, 
                     108, 
                     117, 
                     101 
                  ] 
               } 
            ] 
Self-managed Apache Kafka
1181

AWS Lambda
Developer Guide
         } 
      ] 
   }
}
Conﬁguring self-managed Apache Kafka event sources for Lambda
Before you create an event source mapping for your self-managed Apache Kafka cluster, you need 
to ensure that your cluster and the VPC it resides in are correctly conﬁgured. You also need to make 
sure that your Lambda function's execution role has the necessary IAM permissions.
Follow the instructions in the following sections to conﬁgure your self-managed Apache Kafka 
cluster and Lambda function. To learn how to create the event source mapping, see the section 
called “Adding a Kafka cluster as an event source”.
Topics
• Kafka cluster authentication
• API access and Lambda function permissions
• Conﬁgure network security
Kafka cluster authentication
Lambda supports several methods to authenticate with your self-managed Apache Kafka cluster. 
Make sure that you conﬁgure the Kafka cluster to use one of these supported authentication 
methods. For more information about Kafka security, see the Security section of the Kafka 
documentation.
SASL/SCRAM authentication
Lambda supports Simple Authentication and Security Layer/Salted Challenge Response 
Authentication Mechanism (SASL/SCRAM) authentication with Transport Layer Security (TLS) 
encryption (SASL_SSL). Lambda sends the encrypted credentials to authenticate with the cluster. 
Lambda doesn't support SASL/SCRAM with plaintext (SASL_PLAINTEXT). For more information 
about SASL/SCRAM authentication, see RFC 5802.
Lambda also supports SASL/PLAIN authentication. Because this mechanism uses clear text 
credentials, the connection to the server must use TLS encryption to ensure that the credentials are 
protected.
Self-managed Apache Kafka
1182

AWS Lambda
Developer Guide
For SASL authentication, you store the sign-in credentials as a secret in AWS Secrets Manager. For 
more information about using Secrets Manager, see Create an AWS Secrets Manager secret in the
AWS Secrets Manager User Guide.
Important
To use Secrets Manager for authentication, secrets must be stored in the same AWS region 
as your Lambda function.
Mutual TLS authentication
Mutual TLS (mTLS) provides two-way authentication between the client and server. The client 
sends a certiﬁcate to the server for the server to verify the client, and the server sends a certiﬁcate 
to the client for the client to verify the server.
In self-managed Apache Kafka, Lambda acts as the client. You conﬁgure a client certiﬁcate (as a 
secret in Secrets Manager) to authenticate Lambda with your Kafka brokers. The client certiﬁcate 
must be signed by a CA in the server's trust store.
The Kafka cluster sends a server certiﬁcate to Lambda to authenticate the Kafka brokers with 
Lambda. The server certiﬁcate can be a public CA certiﬁcate or a private CA/self-signed certiﬁcate. 
The public CA certiﬁcate must be signed by a certiﬁcate authority (CA) that's in the Lambda trust 
store. For a private CA/self-signed certiﬁcate, you conﬁgure the server root CA certiﬁcate (as a 
secret in Secrets Manager). Lambda uses the root certiﬁcate to verify the Kafka brokers.
For more information about mTLS, see  Introducing mutual TLS authentication for Amazon MSK as 
an event source.
Conﬁguring the client certiﬁcate secret
The CLIENT_CERTIFICATE_TLS_AUTH secret requires a certiﬁcate ﬁeld and a private key ﬁeld. 
For an encrypted private key, the secret requires a private key password. Both the certiﬁcate and 
private key must be in PEM format.
Note
Lambda supports the PBES1 (but not PBES2) private key encryption algorithms.
Self-managed Apache Kafka
1183

AWS Lambda
Developer Guide
The certiﬁcate ﬁeld must contain a list of certiﬁcates, beginning with the client certiﬁcate, followed 
by any intermediate certiﬁcates, and ending with the root certiﬁcate. Each certiﬁcate must start on 
a new line with the following structure:
-----BEGIN CERTIFICATE-----   
        <certificate contents>
-----END CERTIFICATE-----       
Secrets Manager supports secrets up to 65,536 bytes, which is enough space for long certiﬁcate 
chains.
The private key must be in PKCS #8 format, with the following structure:
-----BEGIN PRIVATE KEY-----   
         <private key contents>
-----END PRIVATE KEY-----             
For an encrypted private key, use the following structure:
-----BEGIN ENCRYPTED PRIVATE KEY-----   
          <private key contents>
-----END ENCRYPTED PRIVATE KEY-----            
The following example shows the contents of a secret for mTLS authentication using an encrypted 
private key. For an encrypted private key, include the private key password in the secret.
{"privateKeyPassword":"testpassword",
"certificate":"-----BEGIN CERTIFICATE-----
MIIE5DCCAsygAwIBAgIRAPJdwaFaNRrytHBto0j5BA0wDQYJKoZIhvcNAQELBQAw
...
j0Lh4/+1HfgyE2KlmII36dg4IMzNjAFEBZiCRoPimO40s1cRqtFHXoal0QQbIlxk
cmUuiAii9R0=
-----END CERTIFICATE-----
-----BEGIN CERTIFICATE-----
MIIFgjCCA2qgAwIBAgIQdjNZd6uFf9hbNC5RdfmHrzANBgkqhkiG9w0BAQsFADBb
...
rQoiowbbk5wXCheYSANQIfTZ6weQTgiCHCCbuuMKNVS95FkXm0vqVD/YpXKwA/no
c8PH3PSoAaRwMMgOSA2ALJvbRz8mpg==
-----END CERTIFICATE-----",
"privateKey":"-----BEGIN ENCRYPTED PRIVATE KEY-----
MIIFKzBVBgkqhkiG9w0BBQ0wSDAnBgkqhkiG9w0BBQwwGgQUiAFcK5hT/X7Kjmgp
Self-managed Apache Kafka
1184

AWS Lambda
Developer Guide
...
QrSekqF+kWzmB6nAfSzgO9IaoAaytLvNgGTckWeUkWn/V0Ck+LdGUXzAC4RxZnoQ
zp2mwJn2NYB7AZ7+imp0azDZb+8YG2aUCiyqb6PnnA==
-----END ENCRYPTED PRIVATE KEY-----"
}
Conﬁguring the server root CA certiﬁcate secret
You create this secret if your Kafka brokers use TLS encryption with certiﬁcates signed by a private 
CA. You can use TLS encryption for VPC, SASL/SCRAM, SASL/PLAIN, or mTLS authentication.
The server root CA certiﬁcate secret requires a ﬁeld that contains the Kafka broker's root CA 
certiﬁcate in PEM format. The following example shows the structure of the secret.
{"certificate":"-----BEGIN CERTIFICATE-----
MIID7zCCAtegAwIBAgIBADANBgkqhkiG9w0BAQsFADCBmDELMAkGA1UEBhMCVVMx
EDAOBgNVBAgTB0FyaXpvbmExEzARBgNVBAcTClNjb3R0c2RhbGUxJTAjBgNVBAoT
HFN0YXJmaWVsZCBUZWNobm9sb2dpZXMsIEluYy4xOzA5BgNVBAMTMlN0YXJmaWVs
ZCBTZXJ2aWNlcyBSb290IENlcnRpZmljYXRlIEF1dG...
-----END CERTIFICATE-----"
}
API access and Lambda function permissions
In addition to accessing your self-managed Kafka cluster, your Lambda function needs permissions 
to perform various API actions. You add these permissions to the function's execution role. If your 
users need access to any API actions, add the required permissions to the identity policy for the 
AWS Identity and Access Management (IAM) user or role.
Required Lambda function permissions
To create and store logs in a log group in Amazon CloudWatch Logs, your Lambda function must 
have the following permissions in its execution role:
• logs:CreateLogGroup
• logs:CreateLogStream
• logs:PutLogEvents
Optional Lambda function permissions
Your Lambda function might also need permissions to:
Self-managed Apache Kafka
1185

AWS Lambda
Developer Guide
• Describe your Secrets Manager secret.
• Access your AWS Key Management Service (AWS KMS) customer managed key.
• Access your Amazon VPC.
• Send records of failed invocations to a destination.
Secrets Manager and AWS KMS permissions
Depending on the type of access control that you're conﬁguring for your Kafka brokers, your 
Lambda function might need permission to access your Secrets Manager secret or to decrypt your 
AWS KMS customer managed key. To access these resources, your function's execution role must 
have the following permissions:
• secretsmanager:GetSecretValue
• kms:Decrypt
VPC permissions
If only users within a VPC can access your self-managed Apache Kafka cluster, your Lambda 
function must have permission to access your Amazon VPC resources. These resources include your 
VPC, subnets, security groups, and network interfaces. To access these resources, your function's 
execution role must have the following permissions:
• ec2:CreateNetworkInterface
• ec2:DescribeNetworkInterfaces
• ec2:DescribeVpcs
• ec2:DeleteNetworkInterface
• ec2:DescribeSubnets
• ec2:DescribeSecurityGroups
Adding permissions to your execution role
To access other AWS services that your self-managed Apache Kafka cluster uses, Lambda uses the 
permissions policies that you deﬁne in your Lambda function's execution role.
By default, Lambda is not permitted to perform the required or optional actions for a self-
managed Apache Kafka cluster. You must create and deﬁne these actions in an IAM trust policy
Self-managed Apache Kafka
1186

AWS Lambda
Developer Guide
for your execution role. This example shows how you might create a policy that allows Lambda to 
access your Amazon VPC resources.
JSON
{ 
        "Version":"2012-10-17", 
        "Statement":[ 
           { 
              "Effect":"Allow", 
              "Action":[ 
                 "ec2:CreateNetworkInterface", 
                 "ec2:DescribeNetworkInterfaces", 
                 "ec2:DescribeVpcs", 
                 "ec2:DeleteNetworkInterface", 
                 "ec2:DescribeSubnets", 
                 "ec2:DescribeSecurityGroups" 
              ], 
              "Resource":"*" 
           } 
        ] 
     }
Granting users access with an IAM policy
By default, users and roles don't have permission to perform event source API operations. To grant 
access to users in your organization or account, you create or update an identity-based policy. For 
more information, see Controlling access to AWS resources using policies in the IAM User Guide.
Conﬁgure network security
To give Lambda full access to self-managed Apache Kafka through your event source mapping, 
either your cluster must use a public endpoint (public IP address), or you must provide access to the 
Amazon VPC you created the cluster in.
When you use self-managed Apache Kafka with Lambda, create AWS PrivateLink VPC endpoints
that provide your function access to the resources in your Amazon VPC.
Self-managed Apache Kafka
1187

AWS Lambda
Developer Guide
Note
AWS PrivateLink VPC endpoints are required for functions with event source mappings that 
use the default (on-demand) mode for event pollers. If your event source mapping uses 
provisioned mode, you don't need to conﬁgure AWS PrivateLink VPC endpoints.
Create an endpoint to provide access to the following resources:
• Lambda — Create an endpoint for the Lambda service principal.
• AWS STS — Create an endpoint for the AWS STS in order for a service principal to assume a role 
on your behalf.
• Secrets Manager — If your cluster uses Secrets Manager to store credentials, create an endpoint 
for Secrets Manager.
Alternatively, conﬁgure a NAT gateway on each public subnet in the Amazon VPC. For more 
information, see the section called “Internet access for VPC functions”.
When you create an event source mapping for self-managed Apache Kafka, Lambda checks 
whether Elastic Network Interfaces (ENIs) are already present for the subnets and security groups 
conﬁgured for your Amazon VPC. If Lambda ﬁnds existing ENIs, it attempts to re-use them. 
Otherwise, Lambda creates new ENIs to connect to the event source and invoke your function.
Note
Lambda functions always run inside VPCs owned by the Lambda service. Your function's 
VPC conﬁguration does not aﬀect the event source mapping. Only the networking 
conﬁguration of the event source's determines how Lambda connects to your event source.
Conﬁgure the security groups for the Amazon VPC containing your cluster. By default, self-
managed Apache Kafka uses the following ports: 9092.
• Inbound rules – Allow all traﬃc on the default broker port for the security group associated 
with your event source. Alternatively, you can use a self-referencing security group rule to allow 
access from instances within the same security group.
Self-managed Apache Kafka
1188

AWS Lambda
Developer Guide
• Outbound rules – Allow all traﬃc on port 443 for external destinations if your function needs to 
communicate with AWS services. Alternatively, you can also use a self-referencing security group 
rule to limit access to the broker if you don't need to communicate with other AWS services.
• Amazon VPC endpoint inbound rules — If you are using an Amazon VPC endpoint, the security 
group associated with your Amazon VPC endpoint must allow inbound traﬃc on port 443 from 
the cluster security group.
If your cluster uses authentication, you can also restrict the endpoint policy for the Secrets 
Manager endpoint. To call the Secrets Manager API, Lambda uses your function role, not the 
Lambda service principal.
Example VPC endpoint policy — Secrets Manager endpoint
{ 
      "Statement": [ 
          { 
              "Action": "secretsmanager:GetSecretValue", 
              "Effect": "Allow", 
              "Principal": { 
                  "AWS": [ 
                      "arn:aws::iam::123456789012:role/my-role" 
                  ] 
              }, 
              "Resource": "arn:aws::secretsmanager:us-west-2:123456789012:secret:my-
secret" 
          } 
      ] 
  }
When you use Amazon VPC endpoints, AWS routes your API calls to invoke your function using 
the endpoint's Elastic Network Interface (ENI). The Lambda service principal needs to call
lambda:InvokeFunction on any roles and functions that use those ENIs.
By default, Amazon VPC endpoints have open IAM policies that allow broad access to resources. 
Best practice is to restrict these policies to perform the needed actions using that endpoint. 
To ensure that your event source mapping is able to invoke your Lambda function, the VPC 
endpoint policy must allow the Lambda service principal to call sts:AssumeRole and
lambda:InvokeFunction. Restricting your VPC endpoint policies to allow only API calls 
Self-managed Apache Kafka
1189

AWS Lambda
Developer Guide
originating within your organization prevents the event source mapping from functioning properly, 
so "Resource": "*" is required in these policies.
The following example VPC endpoint policies show how to grant the required access to the 
Lambda service principal for the AWS STS and Lambda endpoints.
Example VPC Endpoint policy — AWS STS endpoint
{ 
      "Statement": [ 
          { 
              "Action": "sts:AssumeRole", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
      ] 
    }
Example VPC Endpoint policy — Lambda endpoint
{ 
      "Statement": [ 
          { 
              "Action": "lambda:InvokeFunction", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
      ] 
  }
Self-managed Apache Kafka
1190

AWS Lambda
Developer Guide
Processing self-managed Apache Kafka messages with Lambda
Note
If you want to send data to a target other than a Lambda function or enrich the data before 
sending it, see  Amazon EventBridge Pipes.
Topics
• Adding a Kafka cluster as an event source
• Self-managed Apache Kafka conﬁguration parameters
• Using a Kafka cluster as an event source
• Polling and stream starting positions
• Message throughput scaling behavior for self-managed Apache Kafka event source mappings
• Amazon CloudWatch metrics
Adding a Kafka cluster as an event source
To create an event source mapping, add your Kafka cluster as a Lambda function trigger using the 
Lambda console, an AWS SDK, or the AWS Command Line Interface (AWS CLI).
This section describes how to create an event source mapping using the Lambda console and the 
AWS CLI.
Prerequisites
• A self-managed Apache Kafka cluster. Lambda supports Apache Kafka version 0.10.1.0 and later.
• An execution role with permission to access the AWS resources that your self-managed Kafka 
cluster uses.
Customizable consumer group ID
When setting up Kafka as an event source, you can specify a consumer group ID. This consumer 
group ID is an existing identiﬁer for the Kafka consumer group that you want your Lambda 
function to join. You can use this feature to seamlessly migrate any ongoing Kafka record 
processing setups from other consumers to Lambda.
Self-managed Apache Kafka
1191

AWS Lambda
Developer Guide
If you specify a consumer group ID and there are other active pollers within that consumer group, 
Kafka distributes messages across all consumers. In other words, Lambda doesn't receive all 
message for the Kafka topic. If you want Lambda to handle all messages in the topic, turn oﬀ any 
other pollers in that consumer group.
Additionally, if you specify a consumer group ID, and Kafka ﬁnds a valid existing consumer group 
with the same ID, Lambda ignores the StartingPosition parameter for your event source 
mapping. Instead, Lambda begins processing records according to the committed oﬀset of the 
consumer group. If you specify a consumer group ID, and Kafka cannot ﬁnd an existing consumer 
group, then Lambda conﬁgures your event source with the speciﬁed StartingPosition.
The consumer group ID that you specify must be unique among all your Kafka event sources. After 
creating a Kafka event source mapping with the consumer group ID speciﬁed, you cannot update 
this value.
Adding a self-managed Kafka cluster (console)
Follow these steps to add your self-managed Apache Kafka cluster and a Kafka topic as a trigger 
for your Lambda function.
To add an Apache Kafka trigger to your Lambda function (console)
1.
Open the Functions page of the Lambda console.
2.
Choose the name of your Lambda function.
3.
Under Function overview, choose Add trigger.
4.
Under Trigger conﬁguration, do the following:
a.
Choose the Apache Kafka trigger type.
b.
For Bootstrap servers, enter the host and port pair address of a Kafka broker in your 
cluster, and then choose Add. Repeat for each Kafka broker in the cluster.
c.
For Topic name, enter the name of the Kafka topic used to store records in the cluster.
d.
(Optional) For Batch size, enter the maximum number of records to receive in a single 
batch.
e.
For Batch window, enter the maximum amount of seconds that Lambda spends gathering 
records before invoking the function.
f.
(Optional) For Consumer group ID, enter the ID of a Kafka consumer group to join.
Self-managed Apache Kafka
1192

AWS Lambda
Developer Guide
g.
(Optional) For Starting position, choose Latest to start reading the stream from the latest 
record, Trim horizon to start at the earliest available record, or At timestamp to specify a 
timestamp to start reading from.
h.
(Optional) For VPC, choose the Amazon VPC for your Kafka cluster. Then, choose the VPC 
subnets and VPC security groups.
This setting is required if only users within your VPC access your brokers.
i.
(Optional) For Authentication, choose Add, and then do the following:
i.
Choose the access or authentication protocol of the Kafka brokers in your cluster.
•
If your Kafka broker uses SASL/PLAIN authentication, choose BASIC_AUTH.
•
If your broker uses SASL/SCRAM authentication, choose one of the SASL_SCRAM
protocols.
•
If you're conﬁguring mTLS authentication, choose the
CLIENT_CERTIFICATE_TLS_AUTH protocol.
ii.
For SASL/SCRAM or mTLS authentication, choose the Secrets Manager secret key that 
contains the credentials for your Kafka cluster.
j.
(Optional) For Encryption, choose the Secrets Manager secret containing the root CA 
certiﬁcate that your Kafka brokers use for TLS encryption, if your Kafka brokers use 
certiﬁcates signed by a private CA.
This setting applies to TLS encryption for SASL/SCRAM or SASL/PLAIN, and to mTLS 
authentication.
k.
To create the trigger in a disabled state for testing (recommended), clear Enable trigger. 
Or, to enable the trigger immediately, select Enable trigger.
5.
To create the trigger, choose Add.
Adding a self-managed Kafka cluster (AWS CLI)
Use the following example AWS CLI commands to create and view a self-managed Apache Kafka 
trigger for your Lambda function.
Using SASL/SCRAM
If Kafka users access your Kafka brokers over the internet, specify the Secrets Manager secret that 
you created for SASL/SCRAM authentication. The following example uses the create-event-source-
Self-managed Apache Kafka
1193

AWS Lambda
Developer Guide
mapping AWS CLI command to map a Lambda function named my-kafka-function to a Kafka 
topic named AWSKafkaTopic.
aws lambda create-event-source-mapping \  
  --topics AWSKafkaTopic \ 
  --source-access-configuration Type=SASL_SCRAM_512_AUTH,URI=arn:aws:secretsmanager:us-
east-1:111122223333:secret:MyBrokerSecretName \ 
  --function-name arn:aws:lambda:us-east-1:111122223333:function:my-kafka-function \ 
  --self-managed-event-source '{"Endpoints":{"KAFKA_BOOTSTRAP_SERVERS":
["abc3.xyz.com:9092", "abc2.xyz.com:9092"]}}'
Using a VPC
If only Kafka users within your VPC access your Kafka brokers, you must specify your VPC, subnets, 
and VPC security group. The following example uses the create-event-source-mapping AWS 
CLI command to map a Lambda function named my-kafka-function to a Kafka topic named
AWSKafkaTopic.
aws lambda create-event-source-mapping \  
  --topics AWSKafkaTopic \ 
  --source-access-configuration '[{"Type": "VPC_SUBNET", "URI": 
 "subnet:subnet-0011001100"}, {"Type": "VPC_SUBNET", "URI": 
 "subnet:subnet-0022002200"}, {"Type": "VPC_SECURITY_GROUP", "URI": 
 "security_group:sg-0123456789"}]' \ 
  --function-name arn:aws:lambda:us-east-1:111122223333:function:my-kafka-function \ 
  --self-managed-event-source '{"Endpoints":{"KAFKA_BOOTSTRAP_SERVERS":
["abc3.xyz.com:9092", "abc2.xyz.com:9092"]}}'
Viewing the status using the AWS CLI
The following example uses the get-event-source-mapping AWS CLI command to describe the 
status of the event source mapping that you created.
aws lambda get-event-source-mapping 
          --uuid dh38738e-992b-343a-1077-3478934hjkfd7
Self-managed Apache Kafka conﬁguration parameters
All Lambda event source types share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
Apache Kafka.
Self-managed Apache Kafka
1194

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
BatchSize
N
100
Maximum: 10,000
DestinationConﬁg
N
N/A
the section called 
“On-failure destinati 
ons”
Enabled
N
True
 
FilterCriteria
N
N/A
Control which events 
Lambda sends to 
your function
FunctionName
Y
N/A
KMSKeyArn
N
N/A
the section called 
“Encryption of ﬁlter 
criteria”
MaximumBa 
tchingWindowInSeco 
nds
N
500 ms
Batching behavior
ProvisionedPollers 
Conﬁg
N
MinimumPollers : 
default value of 1 if 
not speciﬁed
MaximumPollers : 
default value of 200 
if not speciﬁed
the section called 
“Conﬁguring 
provisioned mode”
SelfManagedEventSo 
urce
Y
N/A
List of Kafka Brokers. 
Can set only on 
Create
SelfManagedKafkaEv 
entSourceConﬁg
N
Contains the 
ConsumerGroupId 
Can set only on 
Create
Self-managed Apache Kafka
1195

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
ﬁeld which defaults 
to a unique value.
SourceAccessConﬁg 
urations
N
No credentials
VPC information 
or authentication 
credentials for the 
cluster
For SASL_PLAIN, set 
to BASIC_AUTH
StartingPosition
Y
N/A
AT_TIMESTAMP, 
TRIM_HORIZON, or 
LATEST
Can set only on 
Create
StartingPositionTi 
mestamp
N
N/A
Required if StartingP 
osition is set to 
AT_TIMESTAMP
Tags
N
N/A
the section called 
“Event source 
mapping tags”
Topics
Y
N/A
Topic name
Can set only on 
Create
Using a Kafka cluster as an event source
When you add your Apache Kafka or Amazon MSK cluster as a trigger for your Lambda function, 
the cluster is used as an event source.
Self-managed Apache Kafka
1196

AWS Lambda
Developer Guide
Lambda reads event data from the Kafka topics that you specify as Topics in a
CreateEventSourceMapping request, based on the StartingPosition that you specify. After 
successful processing, your Kafka topic is committed to your Kafka cluster.
If you specify the StartingPosition as LATEST, Lambda starts reading from the latest 
message in each partition belonging to the topic. Because there can be some delay after trigger 
conﬁguration before Lambda starts reading the messages, Lambda doesn't read any messages 
produced during this window.
Lambda processes records from one or more Kafka topic partitions that you specify and sends 
a JSON payload to your function. A single Lambda payload can contain messages from multiple 
partitions. When more records are available, Lambda continues processing records in batches, 
based on the BatchSize value that you specify in a CreateEventSourceMapping request, until your 
function catches up with the topic.
If your function returns an error for any of the messages in a batch, Lambda retries the whole 
batch of messages until processing succeeds or the messages expire. You can send records that fail 
all retry attempts to an on-failure destination for later processing.
Note
While Lambda functions typically have a maximum timeout limit of 15 minutes, event 
source mappings for Amazon MSK, self-managed Apache Kafka, Amazon DocumentDB, and 
Amazon MQ for ActiveMQ and RabbitMQ only support functions with maximum timeout 
limits of 14 minutes. This constraint ensures that the event source mapping can properly 
handle function errors and retries.
Polling and stream starting positions
Be aware that stream polling during event source mapping creation and updates is eventually 
consistent.
• During event source mapping creation, it may take several minutes to start polling events from 
the stream.
• During event source mapping updates, it may take several minutes to stop and restart polling 
events from the stream.
Self-managed Apache Kafka
1197

AWS Lambda
Developer Guide
This behavior means that if you specify LATEST as the starting position for the stream, the event 
source mapping could miss events during creation or updates. To ensure that no events are missed, 
specify the stream starting position as TRIM_HORIZON or AT_TIMESTAMP.
Message throughput scaling behavior for self-managed Apache Kafka event source mappings
You can choose between two modes of message throughput scaling behavior for your Amazon 
MSK event source mapping:
• the section called “Default (on-demand) mode”
• Provisioned mode
Default (on-demand) mode
When you initially create an self-managed Apache Kafka event source, Lambda allocates a default 
number of event pollers to process all partitions in the Kafka topic. Lambda automatically scales up 
or down the number of event pollers based on message load.
In one-minute intervals, Lambda evaluates the consumer oﬀset lag of all the partitions in the topic. 
If the oﬀset lag is too high, the partition is receiving messages faster than Lambda can process 
them. If necessary, Lambda adds or removes event pollers from the topic. This autoscaling process 
of adding or removing event pollers occurs within three minutes of evaluation.
If your target Lambda function is throttled, Lambda reduces the number of event pollers. This 
action reduces the workload on the function by reducing the number of messages that event 
pollers can retrieve and send to the function.
To monitor the throughput of your Kafka topic, you can view the Apache Kafka consumer metrics, 
such as consumer_lag and consumer_offset.
Conﬁguring provisioned mode
For workloads where you need to ﬁne-tune the throughput of your event source mapping, you 
can use provisioned mode. In provisioned mode, you deﬁne minimum and maximum limits for 
the amount of provisioned event pollers. These provisioned event pollers are dedicated to your 
event source mapping, and can handle unexpected message spikes instantly when they occur. 
We recommend that you use provisioned mode for Kafka workloads that have strict performance 
requirements.
Self-managed Apache Kafka
1198

AWS Lambda
Developer Guide
In Lambda, an event poller is a compute unit capable of handling up to 5 MBps of throughput. 
For reference, suppose your event source produces an average payload of 1MB, and the average 
function duration is 1 sec. If the payload doesn’t undergo any transformation (such as ﬁltering), 
a single poller can support 5 MBps throughput, and 5 concurrent Lambda invocations. Using 
provisioned mode incurs additional costs. For pricing estimates, see AWS Lambda pricing.
In provisioned mode, the range of accepted values for the minimum number of event pollers 
(MinimumPollers) is between 1 and 200, inclusive. The range of accepted values for the 
maximum number of event pollers (MaximumPollers) is between 1 and 2,000, inclusive.
MaximumPollers must be greater than or equal to MinimumPollers. In addition, to maintain 
ordered processing within partitions, Lambda caps the MaximumPollers to the number of 
partitions in the topic.
For more details about choosing appropriate values for minimum and maximum event pollers, see
the section called “Best practices and considerations when using provisioned mode”.
You can conﬁgure provisioned mode for your self-managed Apache Kafka event source mapping 
using the console or the Lambda API.
To conﬁgure provisioned mode for an existing self-managed Apache Kafka event source 
mapping (console)
1.
Open the Functions page of the Lambda console.
2.
Choose the function with the self-managed Apache Kafka event source mapping you want to 
conﬁgure provisioned mode for.
3.
Choose Conﬁguration, then choose Triggers.
4.
Choose the self-managed Apache Kafka event source mapping that you want to conﬁgure 
provisioned mode for, then choose Edit.
5.
Under Event source mapping conﬁguration, choose  Conﬁgure provisioned mode.
• For Minimum event pollers, enter a value between 1 and 200. If you don't specify a value, 
Lambda chooses a default value of 1.
• For Maximum event pollers, enter a value between 1 and 2,000. This value must be greater 
than or equal to your value for Minimum event pollers. If you don't specify a value, Lambda 
chooses a default value of 200.
6.
Choose Save.
Self-managed Apache Kafka
1199

AWS Lambda
Developer Guide
You can conﬁgure provisioned mode programmatically using the ProvisionedPollerConﬁg object in 
your  EventSourceMappingConﬁguration. For example, the following UpdateEventSourceMapping
CLI command conﬁgures a MinimumPollers value of 5, and a MaximumPollers value of 100.
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --provisioned-poller-config '{"MinimumPollers": 5, "MaximumPollers": 100}'
After conﬁguring provisioned mode, you can observe the usage of event pollers for your workload 
by monitoring the ProvisionedPollers metric. For more information, see the section called 
“Event source mapping metrics”.
To disable provisioned mode and return to default (on-demand) mode, you can use the following
UpdateEventSourceMapping CLI command:
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --provisioned-poller-config '{}'
Best practices and considerations when using provisioned mode
The optimal conﬁguration of minimum and maximum event pollers for your event source mapping 
depends on your application's performance requirements. We recommend that you start with the 
default minimum event pollers to baseline the performance proﬁle. Adjust your conﬁguration 
based on observed message processing patterns and your desired performance proﬁle.
For workloads with spiky traﬃc and strict performance needs, increase the minimum event pollers 
to handle sudden surges in messages. To determine the minimum event pollers required, consider 
your workload's messages per second and average payload size, and use the throughput capacity of 
a single event poller (up to 5 MBps) as a reference.
To maintain ordered processing within a partition, Lambda limits the maximum event pollers to 
the number of partitions in the topic. Additionally, the maximum event pollers your event source 
mapping can scale to depends on the function's concurrency settings.
When activating provisioned mode, update your network settings to remove AWS PrivateLink VPC 
endpoints and associated permissions.
Self-managed Apache Kafka
1200

AWS Lambda
Developer Guide
Amazon CloudWatch metrics
Lambda emits the OffsetLag metric while your function processes records. The value of this 
metric is the diﬀerence in oﬀset between the last record written to the Kafka event source topic 
and the last record that your function's consumer group processed. You can use OffsetLag to 
estimate the latency between when a record is added and when your consumer group processes it.
An increasing trend in OffsetLag can indicate issues with pollers in your function's consumer 
group. For more information, see Using CloudWatch metrics with Lambda.
Using event ﬁltering with a self-managed Apache Kafka event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for self-managed Apache Kafka event sources.
Note
Self-managed Apache Kafka event source mappings only support ﬁltering on the value
key.
Topics
• Self-managed Apache Kafka event ﬁltering basics
Self-managed Apache Kafka event ﬁltering basics
Suppose a producer is writing messages to a topic in your self-managed Apache Kafka cluster, 
either in valid JSON format or as plain strings. An example record would look like the following, 
with the message converted to a Base64 encoded string in the value ﬁeld.
{ 
    "mytopic-0":[ 
        { 
            "topic":"mytopic", 
            "partition":0, 
            "offset":15, 
            "timestamp":1545084650987, 
            "timestampType":"CREATE_TIME", 
Self-managed Apache Kafka
1201

AWS Lambda
Developer Guide
            "value":"SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
            "headers":[] 
        } 
    ]
}
Suppose your Apache Kafka producer is writing messages to your topic in the following JSON 
format.
{ 
    "device_ID": "AB1234", 
    "session":{ 
        "start_time": "yyyy-mm-ddThh:mm:ss", 
        "duration": 162 
    }
}
You can use the value key to ﬁlter records. Suppose you wanted to ﬁlter only those records where
device_ID begins with the letters AB. The FilterCriteria object would be as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"value\" : { \"device_ID\" : [ { \"prefix\": \"AB\" } ] } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "value": { 
        "device_ID": [ { "prefix": "AB" } ] 
      }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
Self-managed Apache Kafka
1202

AWS Lambda
Developer Guide
{ "value" : { "device_ID" : [ { "prefix":  "AB" } ] } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:kafka:us-east-2:123456789012:cluster/my-cluster/
b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : { \"device_ID\" : 
 [ { \"prefix\":  \"AB\" } ] } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : { \"device_ID\" : 
 [ { \"prefix\":  \"AB\" } ] } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "value" : { "device_ID" : [ { "prefix":  "AB" } ] } }'
With self-managed Apache Kafka, you can also ﬁlter records where the message is a plain string. 
Suppose you want to ignore those messages where the string is "error". The FilterCriteria
object would look as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"value\" : [ { \"anything-but\": [ \"error\" ] } ] }" 
        } 
Self-managed Apache Kafka
1203

AWS Lambda
Developer Guide
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "value": [ 
        { 
        "anything-but": [ "error" ] 
        } 
    ]
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "value" : [ { "anything-but": [ "error" ] } ] }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:kafka:us-east-2:123456789012:cluster/my-cluster/
b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : [ { \"anything-but\": 
 [ \"error\" ] } ] }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"value\" : [ { \"anything-but\": 
 [ \"error\" ] } ] }"}]}'
Self-managed Apache Kafka
1204

AWS Lambda
Developer Guide
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "value" : [ { "anything-but": [ "error" ] } ] }'
Self-managed Apache Kafka messages must be UTF-8 encoded strings, either plain strings or 
in JSON format. That's because Lambda decodes Kafka byte arrays into UTF-8 before applying 
ﬁlter criteria. If your messages use another encoding, such as UTF-16 or ASCII, or if the message 
format doesn't match the FilterCriteria format, Lambda processes metadata ﬁlters only. The 
following table summarizes the speciﬁc behavior:
Incoming message format
Filter pattern format for 
message properties
Resulting action
Plain string
Plain string
Lambda ﬁlters based on your 
ﬁlter criteria.
Plain string
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Plain string
Valid JSON
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Plain string
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Self-managed Apache Kafka
1205

AWS Lambda
Developer Guide
Incoming message format
Filter pattern format for 
message properties
Resulting action
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Non-UTF-8 encoded string
JSON, plain string, or no 
pattern
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Capturing discarded batches for a self-managed Apache Kafka event source
To retain records of failed event source mapping invocations, add a destination to your function's 
event source mapping. Each record sent to the destination is a JSON document containing 
metadata about the failed invocation. For Amazon S3 destinations, Lambda also sends the entire 
invocation record along with the metadata. You can conﬁgure any Amazon SNS topic, Amazon SQS 
queue, or S3 bucket as a destination.
With Amazon S3 destinations, you can use the Amazon S3 Event Notiﬁcations feature to receive 
notiﬁcations when objects are uploaded to your destination S3 bucket. You can also conﬁgure S3 
Event Notiﬁcations to invoke another Lambda function to perform automated processing on failed 
batches.
Your execution role must have permissions for the destination:
• For SQS destinations: sqs:SendMessage
• For SNS destinations: sns:Publish
• For S3 bucket destinations:  s3:PutObject and s3:ListBucket
You must deploy a VPC endpoint for your on-failure destination service inside your Apache Kafka 
cluster VPC.
Additionally, if you conﬁgured a KMS key on your destination, Lambda needs the following 
permissions depending on the destination type:
• If you've enabled encryption with your own KMS key for an S3 destination, kms:GenerateDataKey
is required. If the KMS key and S3 bucket destination are in a diﬀerent account from your 
Self-managed Apache Kafka
1206

AWS Lambda
Developer Guide
Lambda function and execution role, conﬁgure the KMS key to trust the execution role to allow 
kms:GenerateDataKey.
• If you've enabled encryption with your own KMS key for SQS destination, kms:Decrypt
and kms:GenerateDataKey are required. If the KMS key and SQS queue destination are in a 
diﬀerent account from your Lambda function and execution role, conﬁgure the KMS key to 
trust the execution role to allow kms:Decrypt, kms:GenerateDataKey, kms:DescribeKey, and
kms:ReEncrypt.
• If you've enabled encryption with your own KMS key for SNS destination, kms:Decrypt
and kms:GenerateDataKey are required. If the KMS key and SNS topic destination are in a 
diﬀerent account from your Lambda function and execution role, conﬁgure the KMS key to 
trust the execution role to allow kms:Decrypt, kms:GenerateDataKey, kms:DescribeKey, and
kms:ReEncrypt.
Conﬁguring on-failure destinations for an self-managed Apache Kafka event source mapping
To conﬁgure an on-failure destination using the console, follow these steps:
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Under Function overview, choose Add destination.
4.
For Source, choose Event source mapping invocation.
5.
For Event source mapping, choose an event source that's conﬁgured for this function.
6.
For Condition, select On failure. For event source mapping invocations, this is the only 
accepted condition.
7.
For Destination type, choose the destination type that Lambda sends invocation records to.
8.
For Destination, choose a resource.
9.
Choose Save.
You can also conﬁgure an on-failure destination using the AWS CLI. For example, the following
create-event-source-mapping command adds an event source mapping with an SQS on-failure 
destination to MyFunction:
aws lambda create-event-source-mapping \
--function-name "MyFunction" \
Self-managed Apache Kafka
1207

AWS Lambda
Developer Guide
--event-source-arn arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2 \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sqs:us-
east-1:123456789012:dest-queue"}}'
The following update-event-source-mapping command adds an S3 on-failure destination to the 
event source associated with the input uuid:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--destination-config '{"OnFailure": {"Destination": "arn:aws:s3:::dest-bucket"}}'
To remove a destination, supply an empty string as the argument to the destination-config
parameter:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--destination-config '{"OnFailure": {"Destination": ""}}'
Security best practices for Amazon S3 destinations
Deleting an S3 bucket that's conﬁgured as a destination without removing the destination from 
your function's conﬁguration can create a security risk. If another user knows your destination 
bucket's name, they can recreate the bucket in their AWS account. Records of failed invocations will 
be sent to their bucket, potentially exposing data from your function.
Warning
To ensure that invocation records from your function can't be sent to an S3 bucket 
in another AWS account, add a condition to your function's execution role that limits
s3:PutObject permissions to buckets in your account.
The following example shows an IAM policy that limits your function's s3:PutObject permissions 
to buckets in your account. This policy also gives Lambda the s3:ListBucket permission it needs 
to use an S3 bucket as a destination.
{ 
    "Version": "2012-10-17", 
Self-managed Apache Kafka
1208

AWS Lambda
Developer Guide
    "Statement": [ 
        { 
            "Sid": "S3BucketResourceAccountWrite", 
            "Effect": "Allow", 
            "Action": [ 
                "s3:PutObject", 
                "s3:ListBucket" 
            ], 
            "Resource": [ 
                "arn:aws:s3:::*/*", 
                "arn:aws:s3:::*" 
            ], 
            "Condition": { 
                "StringEquals": { 
                    "s3:ResourceAccount": "111122223333"
                } 
            } 
        } 
    ]
}
To add a permissions policy to your funcion's execution role using the AWS Management Console 
or AWS CLI, refer to the instructions in the following procedures:
Console
To add a permissions policy to a function's execution role (console)
1.
Open the Functions page of the Lambda console.
2.
Select the Lambda function whose execution role you want to modify.
3.
In the Conﬁguration tab, select Permissions.
4.
In the Execution role tab, select your function's Role name to open the role's IAM console 
page.
5.
Add a permissions policy to the role by doing the following:
a.
In the Permissions policies pane, choose Add permissions and select Create inline 
policy.
b.
In Policy editor, select JSON.
c.
Paste the policy you want to add into the editor (replacing the existing JSON), and 
then choose Next.
Self-managed Apache Kafka
1209

AWS Lambda
Developer Guide
d.
Under Policy details, enter a Policy name.
e.
Choose Create policy.
AWS CLI
To add a permissions policy to a function's execution role (CLI)
1.
Create a JSON policy document with the required permissions and save it in a local 
directory.
2.
Use the IAM put-role-policy CLI command to add the permissions to your function's 
execution role. Run the following command from the directory you saved your JSON policy 
document in and replace the role name, policy name, and policy document with your own 
values.
aws iam put-role-policy \
--role-name my_lambda_role \
--policy-name LambdaS3DestinationPolicy \
--policy-document file://my_policy.json
SNS and SQS example invocation record
The following example shows what Lambda sends to an SNS topic or SQS queue destination for 
a failed Kafka event source invocation. Each of the keys under recordsInfo contains both the 
Kafka topic and partition, separated by a hyphen. For example, for the key "Topic-0", Topic is 
the Kafka topic, and 0 is the partition. For each topic and partition, you can use the oﬀsets and 
timestamp data to ﬁnd the original invocation records.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-1:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted" | "MaximumPayloadSizeExceeded", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { // null if record is MaximumPayloadSizeExceeded 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
Self-managed Apache Kafka
1210

AWS Lambda
Developer Guide
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KafkaBatchInfo": { 
        "batchSize": 500, 
        "eventSourceArn": "arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2", 
        "bootstrapServers": "...", 
        "payloadSize": 2039086, // In bytes 
        "recordsInfo": { 
            "Topic-0": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            }, 
            "Topic-1": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            } 
        } 
    }
}
S3 destination example invocation record
For S3 destinations, Lambda sends the entire invocation record along with the metadata to the 
destination. The following example shows that Lambda sends to an S3 bucket destination for a 
failed Kafka event source invocation. In addition to all of the ﬁelds from the previous example for 
SQS and SNS destinations, the payload ﬁeld contains the original invocation record as an escaped 
JSON string.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-1:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted" | "MaximumPayloadSizeExceeded", 
        "approximateInvokeCount": 1 
Self-managed Apache Kafka
1211

AWS Lambda
Developer Guide
    }, 
    "responseContext": { // null if record is MaximumPayloadSizeExceeded 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KafkaBatchInfo": { 
        "batchSize": 500, 
        "eventSourceArn": "arn:aws:kafka:us-east-1:123456789012:cluster/
vpc-2priv-2pub/751d2973-a626-431c-9d4e-d7975eb44dd7-2", 
        "bootstrapServers": "...", 
        "payloadSize": 2039086, // In bytes 
        "recordsInfo": { 
            "Topic-0": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            }, 
            "Topic-1": { 
                "firstRecordOffset": 
 "49601189658422359378836298521827638475320189012309704722", 
                "lastRecordOffset": 
 "49601189658422359378836298522902373528957594348623495186", 
                "firstRecordTimestamp": "2019-11-14T00:38:04.835Z", 
                "lastRecordTimestamp": "2019-11-14T00:38:05.580Z", 
            } 
        } 
    }, 
    "payload": "<Whole Event>" // Only available in S3
}
Tip
We recommend enabling S3 versioning on your destination bucket.
Self-managed Apache Kafka
1212

AWS Lambda
Developer Guide
Troubleshooting self-managed Apache Kafka event source mapping errors
The following topics provide troubleshooting advice for errors and issues that you might encounter 
when using self-managed Apache Kafka with Lambda. If you ﬁnd an issue that is not listed here, 
you can use the Feedback button on this page to report it.
For more help with troubleshooting, visit the AWS Knowledge Center.
Authentication and authorization errors
If any of the permissions required to consume data from the Kafka cluster are missing, 
Lambda displays one of the following error messages in the event source mapping under
LastProcessingResult.
Error messages
• Cluster failed to authorize Lambda
• SASL authentication failed
• Server failed to authenticate Lambda
• Lambda failed to authenticate server
• Provided certiﬁcate or private key is invalid
Cluster failed to authorize Lambda
For SASL/SCRAM or mTLS, this error indicates that the provided user doesn't have all of the 
following required Kafka access control list (ACL) permissions:
• DescribeConﬁgs Cluster
• Describe Group
• Read Group
• Describe Topic
• Read Topic
When you create Kafka ACLs with the required kafka-cluster permissions, specify the topic and 
group as resources. The topic name must match the topic in the event source mapping. The group 
name must match the event source mapping's UUID.
Self-managed Apache Kafka
1213

AWS Lambda
Developer Guide
After you add the required permissions to the execution role, it might take several minutes for the 
changes to take eﬀect.
SASL authentication failed
For SASL/SCRAM or SASL/PLAIN, this error indicates that the provided sign-in credentials aren't 
valid.
Server failed to authenticate Lambda
This error indicates that the Kafka broker failed to authenticate Lambda. This can occur for any of 
the following reasons:
• You didn't provide a client certiﬁcate for mTLS authentication.
• You provided a client certiﬁcate, but the Kafka brokers aren't conﬁgured to use mTLS 
authentication.
• A client certiﬁcate isn't trusted by the Kafka brokers.
Lambda failed to authenticate server
This error indicates that Lambda failed to authenticate the Kafka broker. This can occur for any of 
the following reasons:
• The Kafka brokers use self-signed certiﬁcates or a private CA, but didn't provide the server root 
CA certiﬁcate.
• The server root CA certiﬁcate doesn't match the root CA that signed the broker's certiﬁcate.
• Hostname validation failed because the broker's certiﬁcate doesn't contain the broker's DNS 
name or IP address as a subject alternative name.
Provided certiﬁcate or private key is invalid
This error indicates that the Kafka consumer couldn't use the provided certiﬁcate or private key. 
Make sure that the certiﬁcate and key use PEM format, and that the private key encryption uses a 
PBES1 algorithm.
Event source mapping errors
When you add your Apache Kafka cluster as an event source for your Lambda function, if your 
function encounters an error, your Kafka consumer stops processing records. Consumers of a topic 
Self-managed Apache Kafka
1214

AWS Lambda
Developer Guide
partition are those that subscribe to, read, and process your records. Your other Kafka consumers 
can continue processing records, provided they don't encounter the same error.
To determine the cause of a stopped consumer, check the StateTransitionReason ﬁeld in the 
response of EventSourceMapping. The following list describes the event source errors that you 
can receive:
ESM_CONFIG_NOT_VALID
The event source mapping conﬁguration isn't valid.
EVENT_SOURCE_AUTHN_ERROR
Lambda couldn't authenticate the event source.
EVENT_SOURCE_AUTHZ_ERROR
Lambda doesn't have the required permissions to access the event source.
FUNCTION_CONFIG_NOT_VALID
The function conﬁguration isn't valid.
Note
If your Lambda event records exceed the allowed size limit of 6 MB, they can go 
unprocessed.
Self-managed Apache Kafka
1215

AWS Lambda
Developer Guide
Using schema registries with Kafka event sources in Lambda
Schema registries help you deﬁne and manage data stream schemas. A schema deﬁnes the 
structure and format of a data record. In the context of Kafka event source mappings, you can 
conﬁgure a schema registry to validate the structure and format of Kafka messages against 
predeﬁned schemas before they reach your Lambda function. This adds a layer of data governance 
to your application and allows you to eﬃciently manage data formats, ensure schema compliance, 
and optimize costs through event ﬁltering.
This feature works with all programming languages, but consider these important points:
• Powertools for Lambda provides speciﬁc support for Java, Python, and TypeScript, maintaining 
consistency with existing Kafka development patterns and allowing direct access to business 
objects without custom deserialization code
• This feature is only available for event source mappings using provisioned mode. Schema 
registry doesn't support event source mappings in on-demand mode. If you're using provisioned 
mode and you have a schema registry conﬁgured, you can't change to on-demand mode unless 
you remove your schema registry conﬁguration ﬁrst. For more information, see the section called 
“Provisioned mode”
• You can conﬁgure only one schema registry per event source mapping (ESM). Using a schema 
registry with your Kafka event source may increase your Lambda Event Poller Unit (EPU) usage, 
which is a pricing dimension for Provisioned mode.
Topics
• Schema registry options
• How Lambda performs schema validation for Kafka messages
• Conﬁguring a Kafka schema registry
• Filtering for Avro and Protobuf
• Payload formats and deserialization behavior
• Working with deserialized data in Lambda functions
• Authentication methods for your schema registry
• Error handling and troubleshooting for schema registry issues
Schema registries with event sources
1216

AWS Lambda
Developer Guide
Schema registry options
Lambda supports the following schema registry options:
• AWS Glue Schema Registry
• Conﬂuent Cloud Schema Registry
• Self-managed Conﬂuent Schema Registry
Your schema registry supports validating messages in the following data formats:
• Apache Avro
• Protocol Buﬀers (Protobuf)
• JSON Schema (JSON-SE)
To use a schema registry, ﬁrst ensure that your event source mapping is in provisioned mode. When 
you use a schema registry, Lambda adds metadata about the schema to the payload. For more 
information, see Payload formats and deserialization behavior.
How Lambda performs schema validation for Kafka messages
When you conﬁgure a schema registry, Lambda performs the following steps for each Kafka 
message:
1. Lambda polls the Kafka record from your cluster.
2. Lambda validates selected message attributes in the record against a speciﬁc schema in your 
schema registry.
• If the schema associated with the message is not found in the registry, Lambda sends the 
message to a DLQ with reason code SCHEMA_NOT_FOUND.
3. Lambda deserializes the message according to the schema registry conﬁguration to validate 
the message. If event ﬁltering is conﬁgured, Lambda then performs ﬁltering based on the 
conﬁgured ﬁlter criteria.
• If deserialization fails, Lambda sends the message to a DLQ with reason code
DESERIALIZATION_ERROR. If no DLQ is conﬁgured, Lambda drops the message.
4. If the message is validated by the schema registry, and isn't ﬁltered out by your ﬁlter criteria, 
Lambda invokes your function with the message.
Schema registries with event sources
1217

AWS Lambda
Developer Guide
This feature is intended to validate messages that are already produced using Kafka clients 
integrated with a schema registry. We recommend conﬁguring your Kafka producers to work with 
your schema registry to create properly formatted messages.
Conﬁguring a Kafka schema registry
The following console steps add a Kafka schema registry conﬁguration to your event source 
mapping.
To add a Kafka schema registry conﬁguration to your event source mapping (console)
1.
Open the Function page of the Lambda console.
2.
Choose Conﬁguration.
3.
Choose Triggers.
4.
Select the Kafka event source mapping that you want to conﬁgure a schema registry for, and 
choose Edit.
5.
Under Event poller conﬁguration, choose Conﬁgure schema registry. Your event source 
mapping must be in provisioned mode to see this option.
6.
For Schema registry URI, enter the ARN of your AWS Glue schema registry, or the HTTPS URL 
of your Conﬂuent Cloud schema registry or Self-Managed Conﬂuent Schema Registry.
7.
The following conﬁguration steps tell Lambda how to access your schema registry. For more 
information, see ???.
• For Access conﬁguration type, choose the type of authentication Lambda uses to access 
your schema registry.
• For Access conﬁguration URI, enter the ARN of the Secrets Manager secret to authenticate 
with your schema registry, if applicable. Ensure that your function's execution role contains 
the correct permissions.
8.
The Encryption ﬁeld applies only if your schema registry is signed by a private Certiﬁcate 
Authority (CA) or a certiﬁcate authority (CA) that's not in the Lambda trust store.. If applicable, 
provide the secret key containing the private CA certiﬁcate used by your schema registry for 
TLS encryption.
9.
For Event record format, choose how you want Lambda to deliver the records your function 
after schema validation. For more information, see Payload format examples.
Schema registries with event sources
1218

AWS Lambda
Developer Guide
• If you choose JSON, Lambda delivers the attributes that you select in the Schema validation 
attribute below in standard JSON format. For the attributes that you don't select, Lambda 
delivers them as-is.
• If you choose SOURCE, Lambda delivers the attributes that you select in the Schema 
validation attribute below in its original source format.
10. For Schema validation attribute, select the message attributes that you want Lambda to 
validate and deserialize using your schema registry. You must select at least one of either KEY
or VALUE. If you chose JSON for event record format, Lambda also deserializes the selected 
message attributes before sending them to your function. For more information, see Payload 
formats and deserialization behavior.
11. Choose Save.
You can also use the Lambda API to create or update your event source mapping with a 
schema registry conﬁguration. The following examples demonstrate how to conﬁgure 
an AWS Glue or Conﬂuent schema registry using the AWS CLI, which corresponds to the
UpdateEventSourceMapping and CreateEventSourceMapping API operations in the AWS Lambda 
API Reference:
Important
If you are updating any schema registry conﬁguration ﬁeld using the AWS CLI or the
update-event-source-mapping API, you must update all the ﬁelds of schema registry 
conﬁguration.
Create Event Source Mapping
aws lambda create-event-source-mapping \ 
  --function-name my-schema-validator-function \ 
  --event-source-arn arn:aws:kafka:us-east-1:123456789012:cluster/my-cluster/
a1b2c3d4-5678-90ab-cdef-11111EXAMPLE \ 
  --topics my-kafka-topic \ 
  --provisioned-poller-config MinimumPollers=1,MaximumPollers=1 \ 
  --amazon-managed-kafka-event-source-mapping '{ 
      "SchemaRegistryConfig" : { 
          "SchemaRegistryURI": "https://abcd-ef123.us-west-2.aws.confluent.cloud", 
          "AccessConfigs": [{ 
Schema registries with event sources
1219

AWS Lambda
Developer Guide
              "Type": "BASIC_AUTH",  
              "URI": "arn:aws:secretsmanager:us-
east-1:123456789012:secret:secretName" 
          }], 
          "EventRecordFormat": "JSON", 
          "SchemaValidationConfigs": [ 
          {  
              "Attribute": "KEY"  
          }, 
          {  
              "Attribute": "VALUE"  
          }] 
      } 
  }'
Update AWS Glue Schema Registry
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --amazon-managed-kafka-event-source-mapping '{ 
        "SchemaRegistryConfig" : { 
            "SchemaRegistryURI": "arn:aws:glue:us-east-1:123456789012:registry/
registryName", 
            "EventRecordFormat": "JSON", 
            "SchemaValidationConfigs": [ 
            {  
                "Attribute": "KEY"  
            }, 
            {  
                "Attribute": "VALUE"  
            }] 
        } 
    }'
Update Conﬂuent Schema Registry with Authentication
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --amazon-managed-kafka-event-source-mapping '{ 
        "SchemaRegistryConfig" : { 
            "SchemaRegistryURI": "https://abcd-ef123.us-west-2.aws.confluent.cloud", 
            "AccessConfigs": [{ 
                "Type": "BASIC_AUTH",  
Schema registries with event sources
1220

AWS Lambda
Developer Guide
                "URI": "arn:aws:secretsmanager:us-
east-1:123456789012:secret:secretName" 
            }], 
            "EventRecordFormat": "JSON", 
            "SchemaValidationConfigs": [ 
            {  
                "Attribute": "KEY"  
            }, 
            {  
                "Attribute": "VALUE"  
            }] 
        } 
    }'
Update Conﬂuent Schema Registry without Authentication
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --amazon-managed-kafka-event-source-mapping '{ 
        "SchemaRegistryConfig" : { 
            "SchemaRegistryURI": "https://abcd-ef123.us-west-2.aws.confluent.cloud", 
            "EventRecordFormat": "JSON", 
            "SchemaValidationConfigs": [ 
            {  
                "Attribute": "KEY"  
            }, 
            {  
                "Attribute": "VALUE"  
            }] 
        } 
    }'
Remove Schema Registry Conﬁguration
To remove a schema registry conﬁguration from your event source mapping, you can use the 
CLI command UpdateEventSourceMapping in the AWS Lambda API Reference.
aws lambda update-event-source-mapping \ 
    --uuid a1b2c3d4-5678-90ab-cdef-EXAMPLE11111 \ 
    --amazon-managed-kafka-event-source-mapping '{ 
        "SchemaRegistryConfig" : {} 
    }'
Schema registries with event sources
1221

AWS Lambda
Developer Guide
Filtering for Avro and Protobuf
When using Avro or Protobuf formats with a schema registry, you can apply event ﬁltering to your 
Lambda function. The ﬁlter patterns are applied to the deserialized classic JSON representation 
of your data after schema validation. For example, with an Avro schema deﬁning product details 
including price, you can ﬁlter messages based on the price value:
Note
When being deserialized, Avro is converted to standard JSON, which means it cannot be 
directly converted back to an Avro object. If you need to convert to an Avro object, use the 
SOURCE format instead.
For Protobuf deserialization, ﬁeld names in the resulting JSON match those deﬁned in your 
schema, rather than being converted to camel case as Protobuf typically does. Keep this in 
mind when creating ﬁltering patterns.
aws lambda create-event-source-mapping \ 
    --function-name myAvroFunction \ 
    --topics myAvroTopic \ 
    --starting-position TRIM_HORIZON \ 
    --kafka-bootstrap-servers '["broker1:9092", "broker2:9092"]' \ 
    --schema-registry-config '{ 
        "SchemaRegistryURI": "arn:aws:glue:us-east-1:123456789012:registry/
myAvroRegistry", 
        "EventRecordFormat": "JSON", 
        "SchemaValidationConfigs": [ 
            {  
                "Attribute": "VALUE"  
            } 
        ] 
    }' \ 
    --filter-criteria '{ 
        "Filters": [ 
            { 
                "Pattern": "{ \"value\" : { \"field_1\" : [\"value1\"], \"field_2\" : 
 [\"value2\"] } }" 
            } 
        ] 
    }'
Schema registries with event sources
1222

AWS Lambda
Developer Guide
In this example, the ﬁlter pattern analyzes the value object, matching messages in field_1 with
"value1" and field_2 with "value2". The ﬁlter criteria are evaluated against the deserialized 
data, after Lambda converts the message from Avro format to JSON.
For more detailed information on event ﬁltering, see Lambda event ﬁltering.
Payload formats and deserialization behavior
When using a schema registry, Lambda delivers the ﬁnal payload to your function in a format 
similar to the regular event payload, with some additional ﬁelds. The additional ﬁelds depend on 
the SchemaValidationConfigs parameter. For each attribute that you select for validation (key 
or value), Lambda adds corresponding schema metadata to the payload.
Note
You must update your aws-lambda-java-events to version 3.16.0 or above to use schema 
metadata ﬁelds.
For example, if you validate the value ﬁeld, Lambda adds a ﬁeld called valueSchemaMetadata
to your payload. Similarly, for the key ﬁeld, Lambda adds a ﬁeld called keySchemaMetadata. This 
metadata contains information about the data format and the schema ID used for validation:
"valueSchemaMetadata": { 
    "dataFormat": "AVRO", 
    "schemaId": "a1b2c3d4-5678-90ab-cdef-EXAMPLE11111"
}
The EventRecordFormat parameter can be set to either JSON or SOURCE, which determines how 
Lambda handles schema-validated data before delivering it to your function. Each option provides 
diﬀerent processing capabilities:
• JSON - Lambda deserializes the validated attributes into standard JSON format, making the data 
ready for direct use in languages with native JSON support. This format is ideal when you don't 
need to preserve the original binary format or work with generated classes.
• SOURCE - Lambda preserves the original binary format of the data as a Base64-encoded string, 
allowing direct conversion to Avro or Protobuf objects. This format is essential when working 
with strongly-typed languages or when you need to maintain the full capabilities of Avro or 
Protobuf schemas.
Schema registries with event sources
1223

AWS Lambda
Developer Guide
Based on these format characteristics and language-speciﬁc considerations, we recommend the 
following formats:
Recommended formats based on programming language
Language
Avro
Protobuf
JSON
Java
SOURCE
SOURCE
SOURCE
Python
JSON
JSON
JSON
NodeJS
JSON
JSON
JSON
.NET
SOURCE
SOURCE
SOURCE
Others
JSON
JSON
JSON
The following sections describe these formats in detail and provide example payloads for each 
format.
JSON format
If you choose JSON as the EventRecordFormat, Lambda validates and deserializes the message 
attributes that you've selected in the SchemaValidationConfigs ﬁeld (the key and/or value
attributes). Lambda delivers these selected attributes as base64-encoded strings of their standard 
JSON representation in your function.
Note
When being deserialized, Avro is converted to standard JSON, which means it cannot be 
directly converted back to an Avro object. If you need to convert to an Avro object, use the 
SOURCE format instead.
For Protobuf deserialization, ﬁeld names in the resulting JSON match those deﬁned in your 
schema, rather than being converted to camel case as Protobuf typically does. Keep this in 
mind when creating ﬁltering patterns.
The following shows an example payload, assuming you choose JSON as the
EventRecordFormat, and both the key and value attributes as SchemaValidationConfigs:
Schema registries with event sources
1224

AWS Lambda
Developer Guide
{ 
   "eventSource":"aws:kafka", 
   "eventSourceArn":"arn:aws:kafka:us-east-1:123456789012:cluster/vpc-2priv-2pub/
a1b2c3d4-5678-90ab-cdef-EXAMPLE11111-1", 
   "bootstrapServers":"b-2.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092,b-1.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092", 
   "records":{ 
      "mytopic-0":[ 
         { 
            "topic":"mytopic", 
            "partition":0, 
            "offset":15, 
            "timestamp":1545084650987, 
            "timestampType":"CREATE_TIME", 
            "key":"abcDEFghiJKLmnoPQRstuVWXyz1234==", //Base64 encoded string of JSON 
            "keySchemaMetadata": { 
                "dataFormat": "AVRO", 
                "schemaId": "a1b2c3d4-5678-90ab-cdef-EXAMPLE11111" 
            }, 
            "value":"abcDEFghiJKLmnoPQRstuVWXyz1234", //Base64 encoded string of JSON 
            "valueSchemaMetadata": { 
                "dataFormat": "AVRO", 
                "schemaId": "a1b2c3d4-5678-90ab-cdef-EXAMPLE11111" 
            }, 
            "headers":[ 
               { 
                  "headerKey":[ 
                     104, 
                     101, 
                     97, 
                     100, 
                     101, 
                     114, 
                     86, 
                     97, 
                     108, 
                     117, 
                     101 
                  ] 
               } 
            ] 
         } 
Schema registries with event sources
1225

AWS Lambda
Developer Guide
      ] 
   }
}
In this example:
• Both key and value are base64-encoded strings of their JSON representation after 
deserialization.
• Lambda includes schema metadata for both attributes in keySchemaMetadata and
valueSchemaMetadata.
• Your function can decode the key and value strings to access the deserialized JSON data.
The JSON format is recommended for languages that aren't strongly typed, such as Python or 
Node.js. These languages have native support for converting JSON into objects.
Source format
If you choose SOURCE as the EventRecordFormat, Lambda still validates the record against the 
schema registry, but delivers the original binary data to your function without deserialization. 
This binary data is delivered as a Base64 encoded string of the original byte data, with producer-
appended metadata removed. As a result, you can directly convert the raw binary data into 
Avro and Protobuf objects within your function code. We recommend using Powertools for AWS 
Lambda, which will deserialize the raw binary data and give you Avro and Protobuf objects directly.
For example, if you conﬁgure Lambda to validate both the key and value attributes but use the
SOURCE format, your function receives a payload like this:
{ 
    "eventSource": "aws:kafka", 
    "eventSourceArn": "arn:aws:kafka:us-east-1:123456789012:cluster/vpc-2priv-2pub/
a1b2c3d4-5678-90ab-cdef-EXAMPLE11111-1", 
    "bootstrapServers": "b-2.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092,b-1.demo-cluster-1.a1bcde.c1.kafka.us-
east-1.amazonaws.com:9092", 
    "records": { 
        "mytopic-0": [ 
            { 
                "topic": "mytopic", 
                "partition": 0, 
                "offset": 15, 
Schema registries with event sources
1226

AWS Lambda
Developer Guide
                "timestamp": 1545084650987, 
                "timestampType": "CREATE_TIME", 
                "key": "abcDEFghiJKLmnoPQRstuVWXyz1234==", // Base64 encoded string of 
 Original byte data, producer-appended metadata removed 
                "keySchemaMetadata": { 
                    "dataFormat": "AVRO", 
                    "schemaId": "a1b2c3d4-5678-90ab-cdef-EXAMPLE11111" 
                }, 
                "value": "abcDEFghiJKLmnoPQRstuVWXyz1234==", // Base64 encoded string 
 of Original byte data, producer-appended metadata removed 
                "valueSchemaMetadata": { 
                    "dataFormat": "AVRO", 
                    "schemaId": "a1b2c3d4-5678-90ab-cdef-EXAMPLE11111" 
                }, 
                "headers": [ 
                    { 
                        "headerKey": [ 
                            104, 
                            101, 
                            97, 
                            100, 
                            101, 
                            114, 
                            86, 
                            97, 
                            108, 
                            117, 
                            101 
                        ] 
                    } 
                ] 
            } 
        ] 
    }
}
In this example:
• Both key and value contain the original binary data as Base64 encoded strings.
• Your function needs to handle deserialization using the appropriate libraries.
Schema registries with event sources
1227

AWS Lambda
Developer Guide
Choosing SOURCE for EventRecordFormat is recommended if you're using Avro-generated or 
Protobuf-generated objects, especially with Java functions. This is because Java is strongly typed, 
and requires speciﬁc deserializers for Avro and Protobuf formats. In your function code, you can 
use your preferred Avro or Protobuf library to deserialize the data.
Working with deserialized data in Lambda functions
Powertools for AWS Lambda helps you deserialize Kafka records in your function code based on 
the format you use. This utility simpliﬁes working with Kafka records by handling data conversion 
and providing ready-to-use objects.
To use Powertools for AWS Lambda in your function, you need to add Powertools for AWS Lambda 
either as a layer or include it as a dependency when building your Lambda function. For setup 
instructions and more information, see the Powertools for AWS Lambda documentation for your 
preferred language:
• Powertools for AWS Lambda (Java)
• Powertools for AWS Lambda (Python)
• Powertools for AWS Lambda (TypeScript)
• Powertools for AWS Lambda (.NET)
Note
When working with schema registry integration, you can choose SOURCE or JSON format. 
Each option supports diﬀerent serialization formats as shown below:
Format
Supports
SOURCE
Avro and Protobuf (using Lambda Schema 
Registry integration)
JSON
JSON data
When using the SOURCE or JSON format, you can use Powertools for AWS to help deserialize the 
data in your function code. Here are examples of how to handle diﬀerent data formats:
Schema registries with event sources
1228

AWS Lambda
Developer Guide
AVRO
Java example:
package org.demo.kafka;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.demo.kafka.avro.AvroProduct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import software.amazon.lambda.powertools.kafka.Deserialization;
import software.amazon.lambda.powertools.kafka.DeserializationType;
import software.amazon.lambda.powertools.logging.Logging;
public class AvroDeserializationFunction implements 
 RequestHandler<ConsumerRecords<String, AvroProduct>, String> { 
    private static final Logger LOGGER = 
 LoggerFactory.getLogger(AvroDeserializationFunction.class); 
    @Override 
    @Logging 
    @Deserialization(type = DeserializationType.KAFKA_AVRO) 
    public String handleRequest(ConsumerRecords<String, AvroProduct> records, 
 Context context) { 
        for (ConsumerRecord<String, AvroProduct> consumerRecord : records) { 
            LOGGER.info("ConsumerRecord: {}", consumerRecord); 
            AvroProduct product = consumerRecord.value(); 
            LOGGER.info("AvroProduct: {}", product); 
            String key = consumerRecord.key(); 
            LOGGER.info("Key: {}", key); 
        } 
        return "OK"; 
    }
Schema registries with event sources
1229

AWS Lambda
Developer Guide
}
Python example:
from aws_lambda_powertools.utilities.kafka_consumer.kafka_consumer import 
 kafka_consumer
from aws_lambda_powertools.utilities.kafka_consumer.schema_config import 
 SchemaConfig
from aws_lambda_powertools.utilities.kafka_consumer.consumer_records import 
 ConsumerRecords
from aws_lambda_powertools.utilities.typing import LambdaContext
from aws_lambda_powertools import Logger
logger = Logger(service="kafkaConsumerPowertools")
value_schema_str = open("customer_profile.avsc", "r").read()
schema_config = SchemaConfig(
value_schema_type="AVRO",
value_schema=value_schema_str)
@kafka_consumer(schema_config=schema_config)
def lambda_handler(event: ConsumerRecords, context:LambdaContext): 
  for record in event.records: 
      value = record.value 
      logger.info(f"Received value: {value}")
TypeScript example:
import { kafkaConsumer } from '@aws-lambda-powertools/kafka';
import type { ConsumerRecords } from '@aws-lambda-powertools/kafka/types';
import { Logger } from '@aws-lambda-powertools/logger';
import type { Context } from 'aws-lambda';
const logger = new Logger();
type Value = { 
    id: number; 
    name: string; 
    price: number;
Schema registries with event sources
1230

AWS Lambda
Developer Guide
};
const schema = '{    
    "type": "record",    
    "name": "Product",    
    "fields": [      
        { "name": "id", "type": "int" },      
        { "name": "name", "type": "string" },      
        { "name": "price", "type": "double" }    
    ]  
}';
export const handler = kafkaConsumer<string, Value>( 
    (event: ConsumerRecords<string, Value>, _context: Context) => { 
        for (const record of event.records) { 
            logger.info(Processing record with key: ${record.key}); 
            logger.info(Record value: ${JSON.stringify(record.value)}); 
            // You can add more processing logic here 
        } 
    }, 
    { 
        value: { 
            type: 'avro', 
            schema: schema, 
        }, 
    }
);
.NET example:
using Amazon.Lambda.Core;
using AWS.Lambda.Powertools.Kafka;
using AWS.Lambda.Powertools.Kafka.Avro;
using AWS.Lambda.Powertools.Logging;
using Com.Example;
// Assembly attribute to enable the Lambda function's Kafka event to be converted 
 into a .NET class.
[assembly: LambdaSerializer(typeof(PowertoolsKafkaAvroSerializer))]
namespace ProtoBufClassLibrary;
public class Function
Schema registries with event sources
1231

AWS Lambda
Developer Guide
{ 
    public string FunctionHandler(ConsumerRecords<string, CustomerProfile> records, 
 ILambdaContext context) 
    { 
        foreach (var record in records) 
        { 
            Logger.LogInformation("Processing messagem from topic: {topic}", 
 record.Topic); 
            Logger.LogInformation("Partition: {partition}, Offset: {offset}", 
 record.Partition, record.Offset); 
            Logger.LogInformation("Produced at: {timestamp}", record.Timestamp); 
             
            foreach (var header in record.Headers.DecodedValues()) 
            { 
                Logger.LogInformation($"{header.Key}: {header.Value}"); 
            } 
             
            Logger.LogInformation("Processing order for: {fullName}", 
 record.Value.FullName); 
        } 
     
        return "Processed " + records.Count() + " records"; 
    }
}
PROTOBUF
Java example:
package org.demo.kafka;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.demo.kafka.protobuf.ProtobufProduct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import software.amazon.lambda.powertools.kafka.Deserialization;
import software.amazon.lambda.powertools.kafka.DeserializationType;
import software.amazon.lambda.powertools.logging.Logging;
Schema registries with event sources
1232

AWS Lambda
Developer Guide
public class ProtobufDeserializationFunction 
        implements RequestHandler<ConsumerRecords<String, ProtobufProduct>, String> 
 { 
    private static final Logger LOGGER = 
 LoggerFactory.getLogger(ProtobufDeserializationFunction.class); 
    @Override 
    @Logging 
    @Deserialization(type = DeserializationType.KAFKA_PROTOBUF) 
    public String handleRequest(ConsumerRecords<String, ProtobufProduct> records, 
 Context context) { 
        for (ConsumerRecord<String, ProtobufProduct> consumerRecord : records) { 
            LOGGER.info("ConsumerRecord: {}", consumerRecord); 
            ProtobufProduct product = consumerRecord.value(); 
            LOGGER.info("ProtobufProduct: {}", product); 
            String key = consumerRecord.key(); 
            LOGGER.info("Key: {}", key); 
        } 
        return "OK"; 
    }
}
Python example:
from aws_lambda_powertools.utilities.kafka_consumer.kafka_consumer import 
 kafka_consumer
from aws_lambda_powertools.utilities.kafka_consumer.schema_config import 
 SchemaConfig
from aws_lambda_powertools.utilities.kafka_consumer.consumer_records import 
 ConsumerRecords
from aws_lambda_powertools.utilities.typing import LambdaContext
from aws_lambda_powertools import Logger
from user_pb2 import User # protobuf generated class
logger = Logger(service="kafkaConsumerPowertools")
Schema registries with event sources
1233

AWS Lambda
Developer Guide
schema_config = SchemaConfig(
value_schema_type="PROTOBUF",
value_schema=User)
@kafka_consumer(schema_config=schema_config)
def lambda_handler(event: ConsumerRecords, context:LambdaContext): 
  for record in event.records: 
      value = record.value 
      logger.info(f"Received value: {value}")
TypeScript example:
import { kafkaConsumer } from '@aws-lambda-powertools/kafka';
import type { ConsumerRecords } from '@aws-lambda-powertools/kafka/types';
import { Logger } from '@aws-lambda-powertools/logger';
import type { Context } from 'aws-lambda';
import { Product } from './product.generated.js';
const logger = new Logger();
type Value = { 
    id: number; 
    name: string; 
    price: number;
};
export const handler = kafkaConsumer<string, Value>( 
    (event: ConsumerRecords<string, Value>, _context: Context) => { 
        for (const record of event.records) { 
            logger.info(Processing record with key: ${record.key}); 
            logger.info(Record value: ${JSON.stringify(record.value)}); 
        } 
    }, 
    { 
        value: { 
            type: 'protobuf', 
            schema: Product, 
        }, 
    }
);
Schema registries with event sources
1234

AWS Lambda
Developer Guide
.NET example:
using Amazon.Lambda.Core;
using AWS.Lambda.Powertools.Kafka;
using AWS.Lambda.Powertools.Kafka.Protobuf;
using AWS.Lambda.Powertools.Logging;
using Com.Example;
// Assembly attribute to enable the Lambda function's Kafka event to be converted 
 into a .NET class.
[assembly: LambdaSerializer(typeof(PowertoolsKafkaProtobufSerializer))]
namespace ProtoBufClassLibrary;
public class Function
{ 
    public string FunctionHandler(ConsumerRecords<string, CustomerProfile> records, 
 ILambdaContext context) 
    { 
        foreach (var record in records) 
        { 
            Logger.LogInformation("Processing messagem from topic: {topic}", 
 record.Topic); 
            Logger.LogInformation("Partition: {partition}, Offset: {offset}", 
 record.Partition, record.Offset); 
            Logger.LogInformation("Produced at: {timestamp}", record.Timestamp); 
             
            foreach (var header in record.Headers.DecodedValues()) 
            { 
                Logger.LogInformation($"{header.Key}: {header.Value}"); 
            } 
             
            Logger.LogInformation("Processing order for: {fullName}", 
 record.Value.FullName); 
        } 
     
        return "Processed " + records.Count() + " records"; 
    }
}
JSON
Java example:
Schema registries with event sources
1235

AWS Lambda
Developer Guide
package org.demo.kafka;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import software.amazon.lambda.powertools.kafka.Deserialization;
import software.amazon.lambda.powertools.kafka.DeserializationType;
import software.amazon.lambda.powertools.logging.Logging;
public class JsonDeserializationFunction implements 
 RequestHandler<ConsumerRecords<String, Product>, String> { 
    private static final Logger LOGGER = 
 LoggerFactory.getLogger(JsonDeserializationFunction.class); 
    @Override 
    @Logging 
    @Deserialization(type = DeserializationType.KAFKA_JSON) 
    public String handleRequest(ConsumerRecords<String, Product> consumerRecords, 
 Context context) { 
        for (ConsumerRecord<String, Product> consumerRecord : consumerRecords) { 
            LOGGER.info("ConsumerRecord: {}", consumerRecord); 
            Product product = consumerRecord.value(); 
            LOGGER.info("Product: {}", product); 
            String key = consumerRecord.key(); 
            LOGGER.info("Key: {}", key); 
        } 
        return "OK"; 
    }
}
Python example:
from aws_lambda_powertools.utilities.kafka_consumer.kafka_consumer import 
 kafka_consumer
Schema registries with event sources
1236

AWS Lambda
Developer Guide
from aws_lambda_powertools.utilities.kafka_consumer.schema_config import 
 SchemaConfig
from aws_lambda_powertools.utilities.kafka_consumer.consumer_records import 
 ConsumerRecords
from aws_lambda_powertools.utilities.typing import LambdaContext
from aws_lambda_powertools import Logger
logger = Logger(service="kafkaConsumerPowertools")
schema_config = SchemaConfig(value_schema_type="JSON")
@kafka_consumer(schema_config=schema_config)
def lambda_handler(event: ConsumerRecords, context:LambdaContext): 
  for record in event.records: 
      value = record.value 
      logger.info(f"Received value: {value}")
TypeScript example:
import { kafkaConsumer } from '@aws-lambda-powertools/kafka';
import type { ConsumerRecords } from '@aws-lambda-powertools/kafka/types';
import { Logger } from '@aws-lambda-powertools/logger';
import type { Context } from 'aws-lambda';
const logger = new Logger();
type Value = { 
    id: number; 
    name: string; 
    price: number;
};
export const handler = kafkaConsumer<string, Value>( 
    (event: ConsumerRecords<string, Value>, _context: Context) => { 
        for (const record of event.records) { 
            logger.info(Processing record with key: ${record.key}); 
            logger.info(Record value: ${JSON.stringify(record.value)}); 
            // You can add more processing logic here 
        } 
    }, 
Schema registries with event sources
1237

AWS Lambda
Developer Guide
    { 
        value: { 
            type: 'json', 
        }, 
    }
);
.NET example:
using Amazon.Lambda.Core;
using AWS.Lambda.Powertools.Kafka;
using AWS.Lambda.Powertools.Kafka.Json;
using AWS.Lambda.Powertools.Logging;
using Com.Example;
// Assembly attribute to enable the Lambda function's Kafka event to be converted 
 into a .NET class.
[assembly: LambdaSerializer(typeof(PowertoolsKafkaJsonSerializer))]
namespace JsonClassLibrary;
public class Function
{ 
    public string FunctionHandler(ConsumerRecords<string, CustomerProfile> records, 
 ILambdaContext context) 
    { 
        foreach (var record in records) 
        { 
            Logger.LogInformation("Processing messagem from topic: {topic}", 
 record.Topic); 
            Logger.LogInformation("Partition: {partition}, Offset: {offset}", 
 record.Partition, record.Offset); 
            Logger.LogInformation("Produced at: {timestamp}", record.Timestamp); 
             
            foreach (var header in record.Headers.DecodedValues()) 
            { 
                Logger.LogInformation($"{header.Key}: {header.Value}"); 
            } 
             
            Logger.LogInformation("Processing order for: {fullName}", 
 record.Value.FullName); 
        } 
     
Schema registries with event sources
1238

AWS Lambda
Developer Guide
        return "Processed " + records.Count() + " records"; 
    }
}
Authentication methods for your schema registry
To use a schema registry, Lambda needs to be able to securely access it. If you're working with an 
AWS Glue schema registry, Lambda relies on IAM authentication. This means that your function's
execution role must have the following permissions to access the AWS Glue registry:
• GetRegistry in the AWS Glue Web API Reference
• GetSchemaVersion in the AWS Glue Web API Reference
Example of the required IAM policy:
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "glue:GetRegistry", 
                "glue:GetSchemaVersion" 
            ], 
            "Resource": [ 
                "*" 
            ] 
        } 
    ]
}
Note
For AWS Glue schema registries, if you provide AccessConfigs for a AWS Glue registry, 
Lambda will return a validation exception.
If you're working with a Conﬂuent schema registry, you can choose one of three supported 
authentication methods for the Type parameter of your KafkaSchemaRegistryAccessConﬁg object:
Schema registries with event sources
1239

AWS Lambda
Developer Guide
• BASIC_AUTH — Lambda uses username and password or API Key and API Secret authentication 
to access your registry. If you choose this option, provide the Secrets Manager ARN containing 
your credentials in the URI ﬁeld.
• CLIENT_CERTIFICATE_TLS_AUTH — Lambda uses mutual TLS authentication with client 
certiﬁcates. To use this option, Lambda needs access to both the certiﬁcate and the private key. 
Provide the Secrets Manager ARN containing these credentials in the URI ﬁeld.
• NO_AUTH — The public CA certiﬁcate must be signed by a certiﬁcate authority (CA) that's in 
the Lambda trust store. For a private CA/self-signed certiﬁcate, you conﬁgure the server root CA 
certiﬁcate. To use this option, omit the AccessConfigs parameter.
Additionally, if Lambda needs access to a private CA certiﬁcate to verify your schema registry's TLS 
certiﬁcate, choose SERVER_ROOT_CA_CERT as the Type and provide the Secrets Manager ARN to 
the certiﬁcate in the URI ﬁeld.
Note
To conﬁgure the SERVER_ROOT_CA_CERT option in the console, provide the secret ARN 
containing the certiﬁcate in the Encryption ﬁeld.
The authentication conﬁguration for your schema registry is separate from any authentication 
you've conﬁgured for your Kafka cluster. You must conﬁgure both separately, even if they use 
similar authentication methods.
Error handling and troubleshooting for schema registry issues
When using a schema registry with your Amazon MSK event source, you may encounter various 
errors. This section provides guidance on common issues and how to resolve them.
Conﬁguration errors
These errors occur when setting up your schema registry conﬁguration.
Provisioned mode required
Error message: SchemaRegistryConfig is only available for Provisioned 
Mode. To configure Schema Registry, please enable Provisioned Mode by 
specifying MinimumPollers in ProvisionedPollerConfig.
Schema registries with event sources
1240

AWS Lambda
Developer Guide
Resolution: Enable provisioned mode for your event source mapping by conﬁguring the
MinimumPollers parameter in ProvisionedPollerConfig.
Invalid schema registry URL
Error message: Malformed SchemaRegistryURI provided. Please provide a valid 
URI or ARN. For example, https://schema-registry.example.com:8081 or 
arn:aws:glue:us-east-1:123456789012:registry/ExampleRegistry.
Resolution: Provide a valid HTTPS URL for Conﬂuent Schema Registry or a valid ARN for AWS 
Glue Schema Registry.
Invalid or missing event record format
Error message: EventRecordFormat is a required field for 
SchemaRegistryConfig. Please provide one of supported format types: 
SOURCE, JSON.
Resolution: Specify either SOURCE or JSON as the EventRecordFormat in your schema registry 
conﬁguration.
Duplicate validation attributes
Error message: Duplicate KEY/VALUE Attribute in SchemaValidationConfigs. 
SchemaValidationConfigs must contain at most one KEY/VALUE Attribute.
Resolution: Remove duplicate KEY or VALUE attributes from your SchemaValidationConﬁgs. 
Each attribute type can only appear once.
Missing validation conﬁguration
Error message: SchemaValidationConfigs is a required field for 
SchemaRegistryConfig.
Resolution: Add SchemaValidationConﬁgs to your conﬁguration, specifying at least one 
validation attribute (KEY or VALUE).
Access and permission errors
These errors occur when Lambda cannot access the schema registry due to permission or 
authentication issues.
Schema registries with event sources
1241

AWS Lambda
Developer Guide
AWS Glue Schema Registry access denied
Error message: Cannot access Glue Schema with provided role. Please ensure 
the provided role can perform the GetRegistry and GetSchemaVersion 
Actions on your schema.
Resolution: Add the required permissions (glue:GetRegistry and
glue:GetSchemaVersion) to your function's execution role.
Conﬂuent Schema Registry access denied
Error message: Cannot access Confluent Schema with the provided access 
configuration.
Resolution: Verify that your authentication credentials (stored in Secrets Manager) are correct 
and have the necessary permissions to access the schema registry.
Cross-account AWS Glue Schema Registry
Error message: Cross-account Glue Schema Registry ARN not supported.
Resolution: Use a AWS Glue Schema Registry that's in the same AWS account as your Lambda 
function.
Cross-region AWS Glue Schema Registry
Error message: Cross-region Glue Schema Registry ARN not supported.
Resolution: Use a AWS Glue Schema Registry that's in the same region as your Lambda 
function.
Secret access issues
Error message: Lambda received InvalidRequestException from Secrets 
Manager.
Resolution: Verify that your function's execution role has permission to access the secret and 
that the secret is not encrypted with a default AWS KMS key if accessing from a diﬀerent 
account.
Connection errors
These errors occur when Lambda cannot establish a connection to the schema registry.
Schema registries with event sources
1242

AWS Lambda
Developer Guide
VPC connectivity issues
Error message: Cannot connect to your Schema Registry. Your Kafka cluster's 
VPC must be able to connect to the schema registry. You can provide 
access by configuring AWS PrivateLink or a NAT Gateway or VPC Peering 
between Kafka Cluster VPC and the schema registry VPC.
Resolution: Conﬁgure your VPC networking to allow connections to the schema registry using 
AWS PrivateLink, a NAT Gateway, or VPC peering.
TLS handshake failure
Error message: Unable to establish TLS handshake with the schema registry. 
Please provide correct CA-certificate or client certificate using 
Secrets Manager to access your schema registry.
Resolution: Verify that your CA certiﬁcates and client certiﬁcates (for mTLS) are correct and 
properly conﬁgured in Secrets Manager.
Throttling
Error message: Receiving throttling errors when accessing the schema 
registry. Please increase API TPS limits for your schema registry.
Resolution: Increase the API rate limits for your schema registry or reduce the rate of requests 
from your application.
Self-managed schema registry errors
Error message: Lambda received an internal server an unexpected error from 
the provided self-managed schema registry.
Resolution: Check the health and conﬁguration of your self-managed schema registry server.
Schema registries with event sources
1243

AWS Lambda
Developer Guide
Invoking a Lambda function using an Amazon API Gateway 
endpoint
You can create a web API with an HTTP endpoint for your Lambda function by using Amazon 
API Gateway. API Gateway provides tools for creating and documenting web APIs that route 
HTTP requests to Lambda functions. You can secure access to your API with authentication and 
authorization controls. Your APIs can serve traﬃc over the internet or can be accessible only within 
your VPC.
Tip
Lambda oﬀers two ways to invoke your function through an HTTP endpoint: API Gateway 
and Lambda function URLs. If you're not sure which is the best method for your use case, 
see the section called “API Gateway vs function URLs”.
Resources in your API deﬁne one or more methods, such as GET or POST. Methods have an 
integration that routes requests to a Lambda function or another integration type. You can deﬁne 
each resource and method individually, or use special resource and method types to match all 
requests that ﬁt a pattern. A proxy resource catches all paths beneath a resource. The ANY method 
catches all HTTP methods.
Sections
• Choosing an API type
• Adding an endpoint to your Lambda function
• Proxy integration
• Event format
• Response format
• Permissions
• Sample application
• Tutorial: Using Lambda with API Gateway
• Handling Lambda errors with an API Gateway API
• Select a method to invoke your Lambda function using an HTTP request
API Gateway
1244

AWS Lambda
Developer Guide
Choosing an API type
API Gateway supports three types of APIs that invoke Lambda functions:
• HTTP API: A lightweight, low-latency RESTful API.
• REST API: A customizable, feature-rich RESTful API.
• WebSocket API: A web API that maintains persistent connections with clients for full-duplex 
communication.
HTTP APIs and REST APIs are both RESTful APIs that process HTTP requests and return responses. 
HTTP APIs are newer and are built with the API Gateway version 2 API. The following features are 
new for HTTP APIs:
HTTP API features
• Automatic deployments – When you modify routes or integrations, changes deploy 
automatically to stages that have automatic deployment enabled.
• Default stage – You can create a default stage ($default) to serve requests at the root path of 
your API's URL. For named stages, you must include the stage name at the beginning of the path.
• CORS conﬁguration – You can conﬁgure your API to add CORS headers to outgoing responses, 
instead of adding them manually in your function code.
REST APIs are the classic RESTful APIs that API Gateway has supported since launch. REST APIs 
currently have more customization, integration, and management features.
REST API features
• Integration types – REST APIs support custom Lambda integrations. With a custom integration, 
you can send just the body of the request to the function, or apply a transform template to the 
request body before sending it to the function.
• Access control – REST APIs support more options for authentication and authorization.
• Monitoring and tracing – REST APIs support AWS X-Ray tracing and additional logging options.
For a detailed comparison, see Choose between HTTP APIs and REST APIs in the API Gateway 
Developer Guide.
Choosing an API type
1245

AWS Lambda
Developer Guide
WebSocket APIs also use the API Gateway version 2 API and support a similar feature set. Use a 
WebSocket API for applications that beneﬁt from a persistent connection between the client and 
API. WebSocket APIs provide full-duplex communication, which means that both the client and the 
API can send messages continuously without waiting for a response.
HTTP APIs support a simpliﬁed event format (version 2.0). For an example of an event from an 
HTTP API, see Create AWS Lambda proxy integrations for HTTP APIs in API Gateway.
For more information, see Create AWS Lambda proxy integrations for HTTP APIs in API Gateway.
Adding an endpoint to your Lambda function
To add a public endpoint to your Lambda function
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Under Function overview, choose Add trigger.
4.
Select API Gateway.
5.
Choose Create an API or Use an existing API.
a.
New API: For API type, choose HTTP API. For more information, see Choosing an API 
type.
b.
Existing API: Select the API from the dropdown list or enter the API ID (for example, 
r3pmxmplak).
6.
For Security, choose Open.
7.
Choose Add.
Proxy integration
API Gateway APIs are comprised of stages, resources, methods, and integrations. The stage and 
resource determine the path of the endpoint:
API path format
• /prod/ – The prod stage and root resource.
• /prod/user – The prod stage and user resource.
• /dev/{proxy+} – Any route in the dev stage.
Adding an endpoint to your Lambda function
1246

AWS Lambda
Developer Guide
• / – (HTTP APIs) The default stage and root resource.
A Lambda integration maps a path and HTTP method combination to a Lambda function. You 
can conﬁgure API Gateway to pass the body of the HTTP request as-is (custom integration), or to 
encapsulate the request body in a document that includes all of the request information including 
headers, resource, path, and method.
For more information, see Lambda proxy integrations in API Gateway.
Event format
Amazon API Gateway invokes your function synchronously with an event that contains a JSON 
representation of the HTTP request. For a custom integration, the event is the body of the request. 
For a proxy integration, the event has a deﬁned structure. For an example of a proxy event from 
an API Gateway REST API, see Input format of a Lambda function for proxy integration in the API 
Gateway Developer Guide.
Response format
API Gateway waits for a response from your function and relays the result to the caller. For a 
custom integration, you deﬁne an integration response and a method response to convert the 
output from the function to an HTTP response. For a proxy integration, the function must respond 
with a representation of the response in a speciﬁc format.
The following example shows a response object from a Node.js function. The response object 
represents a successful HTTP response that contains a JSON document.
Example index.mjs – Proxy integration response object (Node.js)
var response = { 
      "statusCode": 200, 
      "headers": { 
        "Content-Type": "application/json" 
      }, 
      "isBase64Encoded": false, 
      "multiValueHeaders": {  
        "X-Custom-Header": ["My value", "My other value"], 
      }, 
      "body": "{\n  \"TotalCodeSize\": 104330022,\n  \"FunctionCount\": 26\n}" 
    }
Event format
1247

AWS Lambda
Developer Guide
The Lambda runtime serializes the response object into JSON and sends it to the API. The API 
parses the response and uses it to create an HTTP response, which it then sends to the client that 
made the original request.
Example HTTP response
< HTTP/1.1 200 OK 
  < Content-Type: application/json 
  < Content-Length: 55 
  < Connection: keep-alive 
  < x-amzn-RequestId: 32998fea-xmpl-4268-8c72-16138d629356 
  < X-Custom-Header: My value 
  < X-Custom-Header: My other value 
  < X-Amzn-Trace-Id: Root=1-5e6aa925-ccecxmplbae116148e52f036 
  < 
  { 
    "TotalCodeSize": 104330022, 
    "FunctionCount": 26 
  }
Permissions
Amazon API Gateway gets permission to invoke your function from the function's resource-
based policy. You can grant invoke permission to an entire API, or grant limited access to a stage, 
resource, or method.
When you add an API to your function by using the Lambda console, using the API Gateway 
console, or in an AWS SAM template, the function's resource-based policy is updated automatically. 
The following is an example function policy.
Example function policy
JSON
{ 
  "Version": "2012-10-17", 
  "Id": "default", 
  "Statement": [ 
    { 
      "Sid": "nodejs-apig-functiongetEndpointPermissionProd-BWDBXMPLXE2F", 
Permissions
1248

AWS Lambda
Developer Guide
      "Effect": "Allow", 
      "Principal": { 
        "Service": "apigateway.amazonaws.com" 
      }, 
      "Action": "lambda:InvokeFunction", 
      "Resource": "arn:aws:lambda:us-east-2:111122223333:function:nodejs-apig-
function-1G3MXMPLXVXYI", 
      "Condition": { 
        "StringEquals": { 
          "aws:SourceAccount": "111122223333" 
        }, 
        "ArnLike": { 
          "aws:SourceArn": "arn:aws:execute-api:us-
east-2:111122223333:ktyvxmpls1/*/GET/" 
        } 
      } 
    } 
  ]
}
You can manage function policy permissions manually with the following API operations:
• AddPermission
• RemovePermission
• GetPolicy
To grant invocation permission to an existing API, use the add-permission command. Example:
aws lambda add-permission \ 
  --function-name my-function \ 
  --statement-id apigateway-get --action lambda:InvokeFunction \ 
  --principal apigateway.amazonaws.com \ 
  --source-arn "arn:aws:execute-api:us-east-2:123456789012:mnh1xmpli7/default/GET/"
You should see the following output:
{ 
    "Statement": "{\"Sid\":\"apigateway-test-2\",\"Effect\":\"Allow\",\"Principal
\":{\"Service\":\"apigateway.amazonaws.com\"},\"Action\":\"lambda:InvokeFunction
\",\"Resource\":\"arn:aws:lambda:us-east-2:123456789012:function:my-function
Permissions
1249

AWS Lambda
Developer Guide
\",\"Condition\":{\"ArnLike\":{\"AWS:SourceArn\":\"arn:aws:execute-api:us-
east-2:123456789012:mnh1xmpli7/default/GET\"}}}"
}
Note
If your function and API are in diﬀerent AWS Regions, the Region identiﬁer in the source 
ARN must match the Region of the function, not the Region of the API. When API Gateway 
invokes a function, it uses a resource ARN that is based on the ARN of the API, but modiﬁed 
to match the function's Region.
The source ARN in this example grants permission to an integration on the GET method of the root 
resource in the default stage of an API, with ID mnh1xmpli7. You can use an asterisk in the source 
ARN to grant permissions to multiple stages, methods, or resources.
Resource patterns
• mnh1xmpli7/*/GET/* – GET method on all resources in all stages.
• mnh1xmpli7/prod/ANY/user – ANY method on the user resource in the prod stage.
• mnh1xmpli7/*/*/* – Any method on all resources in all stages.
For details on viewing the policy and removing statements, see Viewing resource-based IAM 
policies in Lambda.
Sample application
The API Gateway with Node.js sample app includes a function with an AWS SAM template that 
creates a REST API that has AWS X-Ray tracing enabled. It also includes scripts for deploying, 
invoking the function, testing the API, and cleanup.
Tutorial: Using Lambda with API Gateway
In this tutorial, you create a REST API through which you invoke a Lambda function using an HTTP 
request. Your Lambda function will perform create, read, update, and delete (CRUD) operations 
on a DynamoDB table. This function is provided here for demonstration, but you will learn to 
conﬁgure an API Gateway REST API that can invoke any Lambda function.
Sample application
1250

AWS Lambda
Developer Guide
Using API Gateway provides users with a secure HTTP endpoint to invoke your Lambda function 
and can help manage large volumes of calls to your function by throttling traﬃc and automatically 
validating and authorizing API calls. API Gateway also provides ﬂexible security controls using AWS 
Identity and Access Management (IAM) and Amazon Cognito. This is useful for use cases where 
advance authorization is required for calls to your application.
Tip
Lambda oﬀers two ways to invoke your function through an HTTP endpoint: API Gateway 
and Lambda function URLs. If you're not sure which is the best method for your use case, 
see the section called “API Gateway vs function URLs”.
To complete this tutorial, you will go through the following stages:
1. Create and conﬁgure a Lambda function in Python or Node.js to perform operations on a 
DynamoDB table.
2. Create a REST API in API Gateway to connect to your Lambda function.
3. Create a DynamoDB table and test it with your Lambda function in the console.
Tutorial
1251

AWS Lambda
Developer Guide
4. Deploy your API and test the full setup using curl in a terminal.
By completing these stages, you will learn how to use API Gateway to create an HTTP endpoint 
that can securely invoke a Lambda function at any scale. You will also learn how to deploy your API, 
and how to test it in the console and by sending an HTTP request using a terminal.
Create a permissions policy
Before you can create an execution role for your Lambda function, you ﬁrst need to create a 
permissions policy to give your function permission to access the required AWS resources. For this 
tutorial, the policy allows Lambda to perform CRUD operations on a DynamoDB table and write to 
Amazon CloudWatch Logs.
To create the policy
1.
Open the Policies page of the IAM console.
2.
Choose Create Policy.
3.
Choose the JSON tab, and then paste the following custom policy into the JSON editor.
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "Stmt1428341300017", 
      "Action": [ 
        "dynamodb:DeleteItem", 
        "dynamodb:GetItem", 
        "dynamodb:PutItem", 
        "dynamodb:Query", 
        "dynamodb:Scan", 
        "dynamodb:UpdateItem" 
      ], 
      "Effect": "Allow", 
      "Resource": "*" 
    }, 
    { 
      "Sid": "", 
      "Resource": "*", 
Tutorial
1252

AWS Lambda
Developer Guide
      "Action": [ 
        "logs:CreateLogGroup", 
        "logs:CreateLogStream", 
        "logs:PutLogEvents" 
      ], 
      "Effect": "Allow" 
    } 
  ]
}
4.
Choose Next: Tags.
5.
Choose Next: Review.
6.
Under Review policy, for the policy Name, enter lambda-apigateway-policy.
7.
Choose Create policy.
Create an execution role
An execution role is an AWS Identity and Access Management (IAM) role that grants a Lambda 
function permission to access AWS services and resources. To enable your function to perform 
operations on a DynamoDB table, you attach the permissions policy you created in the previous 
step.
To create an execution role and attach your custom permissions policy
1.
Open the Roles page of the IAM console.
2.
Choose Create role.
3.
For the type of trusted entity, choose AWS service, then for the use case, choose Lambda.
4.
Choose Next.
5.
In the policy search box, enter lambda-apigateway-policy.
6.
In the search results, select the policy that you created (lambda-apigateway-policy), and 
then choose Next.
7.
Under Role details, for the Role name, enter lambda-apigateway-role, then choose
Create role.
Create the Lambda function
1.
Open the Functions page of the Lambda console and choose Create Function.
Tutorial
1253

AWS Lambda
Developer Guide
2.
Choose Author from scratch.
3.
For Function name, enter LambdaFunctionOverHttps.
4.
For Runtime, choose the latest Node.js or Python runtime.
5.
Under Permissions, expand Change default execution role.
6.
Choose Use an existing role, and then select the lambda-apigateway-role role that you 
created earlier.
7.
Choose Create function.
8.
In the Code source pane, replace the default code with the following Node.js or Python code.
Node.js
The region setting must match the AWS Region where you deploy the function and create 
the DynamoDB table.
Example index.mjs
import { DynamoDBDocumentClient, PutCommand, GetCommand,  
         UpdateCommand, DeleteCommand} from "@aws-sdk/lib-dynamodb";
import { DynamoDBClient } from "@aws-sdk/client-dynamodb";
const ddbClient = new DynamoDBClient({ region: "us-east-2" });
const ddbDocClient = DynamoDBDocumentClient.from(ddbClient);
// Define the name of the DDB table to perform the CRUD operations on
const tablename = "lambda-apigateway";
/** 
 * Provide an event that contains the following keys: 
 * 
 *   - operation: one of 'create,' 'read,' 'update,' 'delete,' or 'echo' 
 *   - payload: a JSON object containing the parameters for the table item 
 *     to perform the operation on 
 */
export const handler = async (event, context) => { 
    
     const operation = event.operation; 
    
     if (operation == 'echo'){ 
          return(event.payload); 
     } 
Tutorial
1254

AWS Lambda
Developer Guide
     
    else {  
        event.payload.TableName = tablename; 
        let response; 
         
        switch (operation) { 
          case 'create': 
               response = await ddbDocClient.send(new 
 PutCommand(event.payload)); 
               break; 
          case 'read': 
               response = await ddbDocClient.send(new 
 GetCommand(event.payload)); 
               break; 
          case 'update': 
               response = ddbDocClient.send(new UpdateCommand(event.payload)); 
               break; 
          case 'delete': 
               response = ddbDocClient.send(new DeleteCommand(event.payload)); 
               break; 
          default: 
            response = 'Unknown operation: ${operation}'; 
          } 
        console.log(response); 
        return response; 
    }
};
Python
Example lambda_function.py
import boto3
# Define the DynamoDB table that Lambda will connect to
table_name = "lambda-apigateway"
# Create the DynamoDB resource
dynamo = boto3.resource('dynamodb').Table(table_name)
# Define some functions to perform the CRUD operations
def create(payload): 
    return dynamo.put_item(Item=payload['Item'])
Tutorial
1255

AWS Lambda
Developer Guide
def read(payload): 
    return dynamo.get_item(Key=payload['Key'])
def update(payload): 
    return dynamo.update_item(**{k: payload[k] for k in ['Key', 
 'UpdateExpression',  
    'ExpressionAttributeNames', 'ExpressionAttributeValues'] if k in payload})
def delete(payload): 
    return dynamo.delete_item(Key=payload['Key'])
def echo(payload): 
    return payload
operations = { 
    'create': create, 
    'read': read, 
    'update': update, 
    'delete': delete, 
    'echo': echo,
}
def lambda_handler(event, context): 
    '''Provide an event that contains the following keys: 
      - operation: one of the operations in the operations dict below 
      - payload: a JSON object containing parameters to pass to the  
        operation being performed 
    ''' 
     
    operation = event['operation'] 
    payload = event['payload'] 
     
    if operation in operations: 
        return operations[operation](payload) 
         
    else: 
        raise ValueError(f'Unrecognized operation "{operation}"')
Tutorial
1256

AWS Lambda
Developer Guide
Note
In this example, the name of the DynamoDB table is deﬁned as a variable in your 
function code. In a real application, best practice is to pass this parameter as an 
environment variable and to avoid hardcoding the table name. For more information 
see Using AWS Lambda environment variables.
9.
In the DEPLOY section, choose Deploy to update your function's code:
Test the function
Before integrating your function with API Gateway, conﬁrm that you have deployed the function 
successfully. Use the Lambda console to send a test event to your function.
1.
On the Lambda console page for your function, choose the Test tab.
2.
Scroll down to the Event JSON section and replace the default event with the following. This 
event matches the structure expected by the Lambda function.
{ 
    "operation": "echo", 
    "payload": { 
        "somekey1": "somevalue1", 
        "somekey2": "somevalue2" 
    }
Tutorial
1257

AWS Lambda
Developer Guide
}
3.
Choose Test.
4.
Under Executing function: succeeded, expand Details. You should see the following response:
{ 
  "somekey1": "somevalue1", 
  "somekey2": "somevalue2"
}
Create a REST API using API Gateway
In this step, you create the API Gateway REST API you will use to invoke your Lambda function.
To create the API
1.
Open the API Gateway console.
2.
Choose Create API.
3.
In the REST API box, choose Build.
4.
Under API details, leave New API selected, and for API Name, enter DynamoDBOperations.
5.
Choose Create API.
Create a resource on your REST API
To add an HTTP method to your API, you ﬁrst need to create a resource for that method to operate 
on. Here you create the resource to manage your DynamoDB table.
To create the resource
1.
In the API Gateway console, on the Resources page for your API, choose Create resource.
2.
In Resource details, for Resource name enter DynamoDBManager.
3.
Choose Create Resource.
Tutorial
1258

AWS Lambda
Developer Guide
Create an HTTP POST method
In this step, you create a method (POST) for your DynamoDBManager resource. You link this POST
method to your Lambda function so that when the method receives an HTTP request, API Gateway 
invokes your Lambda function.
Note
For the purpose of this tutorial, one HTTP method (POST) is used to invoke a single 
Lambda function which carries out all of the operations on your DynamoDB table. In a real 
application, best practice is to use a diﬀerent Lambda function and HTTP method for each 
operation. For more information, see The Lambda monolith in Serverless Land.
To create the POST method
1.
On the Resources page for your API, ensure that the /DynamoDBManager resource is 
highlighted. Then, in the Methods pane, choose Create method.
2.
For Method type, choose POST.
3.
For Integration type, leave Lambda function selected.
4.
For Lambda function, choose the Amazon Resource Name (ARN) for your function 
(LambdaFunctionOverHttps).
5.
Choose Create method.
Create a DynamoDB table
Create an empty DynamoDB table that your Lambda function will perform CRUD operations on.
To create the DynamoDB table
1.
Open the Tables page of the DynamoDB console.
2.
Choose Create table.
3.
Under Table details, do the following:
1. For Table name, enter lambda-apigateway.
2. For Partition key, enter id, and keep the data type set as String.
Tutorial
1259

AWS Lambda
Developer Guide
4.
Under Table settings, keep the Default settings.
5.
Choose Create table.
Test the integration of API Gateway, Lambda, and DynamoDB
You're now ready to test the integration of your API Gateway API method with your Lambda 
function and your DynamoDB table. Using the API Gateway console, you send requests directly to 
your POST method using the console's test function. In this step, you ﬁrst use a create operation 
to add a new item to your DynamoDB table, then you use an update operation to modify the item.
Test 1: To create a new item in your DynamoDB table
1.
In the API Gateway console, choose your API (DynamoDBOperations).
2.
Choose the POST method under the DynamoDBManager resource.
3.
Choose the Test tab. You might need to choose the right arrow button to show the tab.
4.
Under Test method, leave Query strings and Headers empty. For Request body, paste the 
following JSON:
{ 
  "operation": "create", 
  "payload": { 
    "Item": { 
      "id": "1234ABCD", 
      "number": 5 
    } 
  }
}
5.
Choose Test.
The results that are displayed when the test completes should show status 200. This status 
code indicates that the create operation was successful.
To conﬁrm, check that your DynamoDB table now contains the new item.
6.
Open the Tables page of the DynamoDB console and choose the lambda-apigateway table.
7.
Chose Explore table items. In the Items returned pane, you should see one item with the id
1234ABCD and the number 5. Example:
Tutorial
1260

AWS Lambda
Developer Guide
Test 2: To update the item in your DynamoDB table
1.
In the API Gateway console, return to your POST method's Test tab.
2.
Under Test method, leave Query strings and Headers empty. For Request body, paste the 
following JSON:
{ 
    "operation": "update", 
    "payload": { 
        "Key": { 
            "id": "1234ABCD" 
        }, 
        "UpdateExpression": "SET #num = :newNum", 
        "ExpressionAttributeNames": { 
            "#num": "number" 
        }, 
        "ExpressionAttributeValues": { 
            ":newNum": 10 
        } 
    }
}
3.
Choose Test.
The results which are displayed when the test completes should show status 200. This status 
code indicates that the update operation was successful.
To conﬁrm, check that the item in your DynamoDB table has been modiﬁed.
4.
Open the Tables page of the DynamoDB console and choose the lambda-apigateway table.
5.
Chose Explore table items. In the Items returned pane, you should see one item with the id
1234ABCD and the number 10.
Tutorial
1261

AWS Lambda
Developer Guide
Deploy the API
For a client to call the API, you must create a deployment and an associated stage. A stage 
represents a snapshot of your API including its methods and integrations.
To deploy the API
1.
Open the APIs page of the API Gateway console and choose the DynamoDBOperations API.
2.
On the Resources page for your API choose Deploy API.
3.
For Stage, choose *New stage*, then for Stage name, enter test.
4.
Choose Deploy.
5.
In the Stage details pane, copy the Invoke URL. You will use this in the next step to invoke 
your function using an HTTP request.
Use curl to invoke your function using HTTP requests
You can now invoke your Lambda function by issuing an HTTP request to your API. In this step, 
you will create a new item in your DynamoDB table and then perform read, update, and delete 
operations on that item.
To create an item in your DynamoDB table using curl
1.
Run the following curl command using the invoke URL you copied in the previous step. This 
command uses the following options:
• -H: Adds a custom header to the request. Here, it speciﬁes the content type as JSON.
• -d: Sends data in the request body. This option uses an HTTP POST method by default.
Tutorial
1262

AWS Lambda
Developer Guide
Linux/macOS
curl https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/DynamoDBManager 
 \
-H "Content-Type: application/json" \
-d '{"operation": "create", "payload": {"Item": {"id": "5678EFGH", "number": 
 15}}}'
PowerShell
curl.exe 'https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/
DynamoDBManager' -H 'Content-Type: application/json' -d '{\"operation\": 
 \"create\", \"payload\": {\"Item\": {\"id\": \"5678EFGH\", \"number\": 15}}}'
If the operation was successful, you should see a response returned with an HTTP status code 
of 200.
2.
You can also use the DynamoDB console to verify that the new item is in your table by doing 
the following:
1. Open the Tables page of the DynamoDB console and choose the lambda-apigateway
table.
2. Choose Explore table items. In the Items returned pane, you should see an item with the id
5678EFGH and the number 15.
To read the item in your DynamoDB table using curl
•
Run the following curl command to read the value of the item you just created. Use your own 
invoke URL.
Linux/macOS
curl https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/DynamoDBManager 
 \
-H "Content-Type: application/json" \
-d '{"operation": "read", "payload": {"Key": {"id": "5678EFGH"}}}'
Tutorial
1263

AWS Lambda
Developer Guide
PowerShell
curl.exe 'https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/
DynamoDBManager' -H 'Content-Type: application/json' -d '{\"operation\": \"read
\", \"payload\": {\"Key\": {\"id\": \"5678EFGH\"}}}'
You should see output like one of the following depending on whether you chose the Node.js 
or Python function code:
Node.js
{"$metadata":
{"httpStatusCode":200,"requestId":"7BP3G5Q0C0O1E50FBQI9NS099JVV4KQNSO5AEMVJF66Q9ASUAAJG"
"attempts":1,"totalRetryDelay":0},"Item":{"id":"5678EFGH","number":15}}
Python
{"Item":{"id":"5678EFGH","number":15},"ResponseMetadata":
{"RequestId":"QNDJICE52E86B82VETR6RKBE5BVV4KQNSO5AEMVJF66Q9ASUAAJG",
"HTTPStatusCode":200,"HTTPHeaders":{"server":"Server","date":"Wed, 31 Jul 2024 
 00:37:01 GMT","content-type":"application/x-amz-json-1.0",
"content-length":"52","connection":"keep-alive","x-amzn-
requestid":"QNDJICE52E86B82VETR6RKBE5BVV4KQNSO5AEMVJF66Q9ASUAAJG","x-amz-
crc32":"2589610852"},
"RetryAttempts":0}}
To update the item in your DynamoDB table using curl
1.
Run the following curl command to update the item you just created by changing the
number value. Use your own invoke URL.
Linux/macOS
curl https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/DynamoDBManager 
 \
-H "Content-Type: application/json" \
Tutorial
1264

AWS Lambda
Developer Guide
-d '{"operation": "update", "payload": {"Key": {"id": "5678EFGH"}, 
 "UpdateExpression": "SET #num = :new_value", "ExpressionAttributeNames": 
 {"#num": "number"}, "ExpressionAttributeValues": {":new_value": 42}}}'
PowerShell
curl.exe 'https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/
DynamoDBManager' -H 'Content-Type: application/json' -d '{\"operation\": 
 \"update\", \"payload\": {\"Key\": {\"id\": \"5678EFGH\"}, \"UpdateExpression
\": \"SET #num = :new_value\", \"ExpressionAttributeNames\": {\"#num\": \"number
\"}, \"ExpressionAttributeValues\": {\":new_value\": 42}}}'
2.
To conﬁrm that the value of number for the item has been updated, run another read 
command:
Linux/macOS
curl https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/DynamoDBManager 
 \
-H "Content-Type: application/json" \
-d '{"operation": "read", "payload": {"Key": {"id": "5678EFGH"}}}'
PowerShell
curl.exe 'https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/
DynamoDBManager' -H 'Content-Type: application/json' -d '{\"operation\": \"read
\", \"payload\": {\"Key\": {\"id\": \"5678EFGH\"}}}'
To delete the item in your DynamoDB table using curl
1.
Run the following curl command to delete the item you just created. Use your own invoke 
URL.
Linux/macOS
curl https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/DynamoDBManager 
 \
-H "Content-Type: application/json" \
-d '{"operation": "delete", "payload": {"Key": {"id": "5678EFGH"}}}'
Tutorial
1265

AWS Lambda
Developer Guide
PowerShell
curl.exe 'https://l8togsqxd8.execute-api.us-east-2.amazonaws.com/test/
DynamoDBManager' -H 'Content-Type: application/json' -d '{\"operation\": 
 \"delete\", \"payload\": {\"Key\": {\"id\": \"5678EFGH\"}}}'
2.
Conﬁrm that the delete operation was successful. In the Items returned pane of the 
DynamoDB console Explore items page, verify that the item with id 5678EFGH is no longer in 
the table.
Clean up your resources (optional)
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the API
1.
Open the APIs page of the API Gateway console.
2.
Select the API you created.
3.
Choose Actions, Delete.
4.
Choose Delete.
Tutorial
1266

AWS Lambda
Developer Guide
To delete the DynamoDB table
1.
Open the Tables page of the DynamoDB console.
2.
Select the table you created.
3.
Choose Delete.
4.
Enter delete in the text box.
5.
Choose Delete table.
Handling Lambda errors with an API Gateway API
API Gateway treats all invocation and function errors as internal errors. If the Lambda API rejects 
the invocation request, API Gateway returns a 500 error code. If the function runs but returns an 
error, or returns a response in the wrong format, API Gateway returns a 502. In both cases, the 
body of the response from API Gateway is {"message": "Internal server error"}.
Note
API Gateway does not retry any Lambda invocations. If Lambda returns an error, API 
Gateway returns an error response to the client.
The following example shows an X-Ray trace map for a request that resulted in a function error and 
a 502 from API Gateway. The client receives the generic error message.
To customize the error response, you must catch errors in your code and format a response in the 
required format.
Example index.mjs – Error formatting
var formatError = function(error){ 
  var response = { 
Errors
1267

AWS Lambda
Developer Guide
    "statusCode": error.statusCode, 
    "headers": { 
      "Content-Type": "text/plain", 
      "x-amzn-ErrorType": error.code 
    }, 
    "isBase64Encoded": false, 
    "body": error.code + ": " + error.message 
  } 
  return response
}
API Gateway converts this response into an HTTP error with a custom status code and body. In the 
trace map, the function node is green because it handled the error.
Select a method to invoke your Lambda function using an HTTP 
request
Many common use cases for Lambda involve invoking your function using an HTTP request. For 
example, you might want a web application to invoke your function through a browser request. 
Lambda functions can also be used to create full REST APIs, handle user interactions from mobile 
apps, process data from external services via HTTP calls, or create custom webhooks.
The following sections explain what your choices are for invoking Lambda through HTTP and 
provide information to help you make the right decision for your particular use case.
What are your choices when selecting an HTTP invoke method?
Lambda oﬀers two main methods to invoke a function using an HTTP request - function URLs and
API Gateway. The key diﬀerences between these two options are as follows:
• Lambda function URLs provide a simple, direct HTTP endpoint for a Lambda function. They are 
optimized for simplicity and cost-eﬀectiveness and provide the fastest path to expose a Lambda 
function via HTTP.
API Gateway vs function URLs
1268

AWS Lambda
Developer Guide
• API Gateway is a more advanced service for building fully-featured APIs. API Gateway is 
optimized for building and managing productions APIs at scale and provides comprehensive 
tools for security, monitoring, and traﬃc management.
Recommendations if you already know your requirements
If you're already clear on your requirements, here are our basic recommendations:
We recommend function URLs for simple applications or prototyping where you only need basic 
authentication methods and request/response handling and where you want to keep costs and 
complexity to a minimum.
API Gateway is a better choice for production applications at scale or for cases where you need 
more advanced features like OpenAPI Description support, a choice of authentication options, 
custom domain names, or rich request/response handling including throttling, caching, and 
request/response transformation.
What to consider when selecting a method to invoke your Lambda function
When selecting between function URLs and API Gateway, you need to consider the following 
factors:
• Your authentication needs, such as whether you require OAuth or Amazon Cognito to 
authenticate users
• Your scaling requirements and the complexity of the API you want to implement
• Whether you need advanced features such as request validation and request/response 
formatting
• Your monitoring requirements
• Your cost goals
By understanding these factors, you can select the option that best balances your security, 
complexity, and cost requirements.
The following information summarizes the main diﬀerences between the two options.
Authentication
• Function URLs provide basic authentication options through AWS Identity and Access 
Management (IAM). You can conﬁgure your endpoints to be either public (no authentication) or 
API Gateway vs function URLs
1269

AWS Lambda
Developer Guide
to require IAM authentication. With IAM authentication, you can use standard AWS credentials 
or IAM roles to control access. While straightforward to set up, this approach provides limited 
options compared with other authenticaton methods.
• API Gateway provides access to a more comprehensive range of authentication options. As 
well as IAM authentication, you can use Lambda authorizers (custom authentication logic),
Amazon Cognito user pools, and OAuth2.0 ﬂows. This ﬂexibility allows you to implement 
complex authentication schemes, including third-party authentication providers, token-based 
authentication, and multi-factor authentication.
Request/response handling
• Function URLs provide basic HTTP request and response handling. They support standard HTTP 
methods and include built-in cross-origin resource sharing (CORS) support. While they can 
handle JSON payloads and query parameters naturally, they don't oﬀer request transformation 
or validation capabilities. Response handling is similarly straightforward – the client receives the 
response from your Lambda function exactly as Lambda returns it.
• API Gateway provides sophisticated request and response handling capabilities. You can deﬁne 
request validators, transform requests and responses using mapping templates, set up request/
response headers, and implement response caching. API Gateway also supports binary payloads 
and custom domain names and can modify responses before they reach the client. You can set 
up models for request/response validation and transformation using JSON Schema.
Scaling
• Function URLs scale directly with your Lambda function's concurrency limits and handle traﬃc 
spikes by scaling your function up to its maximum conﬁgured concurrency limit. Once that limit 
is reached, Lambda responds to additional requests with HTTP 429 responses. There's no built-
in queuing mechanism, so handling scaling is entirely dependent on your Lambda function's 
conﬁguration. By default, Lambda functions have a limit of 1,000 concurrent executions per AWS 
Region.
• API Gateway provides additional scaling capabilities on top of Lambda's own scaling. It includes 
built-in request queuing and throttling controls, allowing you to manage traﬃc spikes more 
gracefully. API Gateway can handle up to 10,000 requests per second per region by default, 
with a burst capacity of 5,000 requests per second. It also provides tools to throttle requests at 
diﬀerent levels (API, stage, or method) to protect your backend.
API Gateway vs function URLs
1270

AWS Lambda
Developer Guide
Monitoring
• Function URLs oﬀer basic monitoring through Amazon CloudWatch metrics, including request 
count, latency, and error rates. You get access to standard Lambda metrics and logs, which show 
the raw requests coming into your function. While this provides essential operational visibility, 
the metrics are focused mainly on function execution.
• API Gateway provides comprehensive monitoring capabilities including detailed metrics, logging, 
and tracing options. You can monitor API calls, latency, error rates, and cache hit/miss rates 
through CloudWatch. API Gateway also integrates with AWS X-Ray for distributed tracing and 
provides customizable logging formats.
Cost
• Function URLs follow the standard Lambda pricing model – you only pay for function 
invocations and compute time. There are no additional charges for the URL endpoint itself. This 
makes it a cost-eﬀective choice for simple APIs or low-traﬃc applications if you don't need the 
additional features of API Gateway.
• API Gateway oﬀers a free tier that includes one million API calls received for REST APIs and 
one million API calls received for HTTP APIs. After this, API Gateway charges for API calls, data 
transfer, and caching (if enabled). Refer to the API Gateway pricing page to understand the costs 
for your own use case.
Other features
• Function URLs are designed for simplicity and direct Lambda integration. They support both 
HTTP and HTTPS endpoints, oﬀer built-in CORS support, and provide dual-stack (IPv4 and IPv6) 
endpoints. While they lack advanced features, they excel in scenarios where you need a quick, 
straightforward way to expose Lambda functions via HTTP.
• API Gateway includes numerous additional features such as API versioning, stage management, 
API keys for usage plans, API documentation through Swagger/OpenAPI, WebSocket APIs, 
private APIs within a VPC, and WAF integration for additional security. It also supports canary 
deployments, mock integrations for testing, and integration with other AWS services beyond 
Lambda.
API Gateway vs function URLs
1271

AWS Lambda
Developer Guide
Select a method to invoke your Lambda function
Now that you've read about the criteria for selecting between Lambda function URLs and API 
Gateway and the key diﬀerences between them, you can select the option that best meets your 
needs and use the following resources to help you get started using it.
Function URLs
Get started with function URLs with the following resources
• Follow the tutorial Creating a Lambda function with a function URL
• Learn more about function URLs in the the section called “Function URLs” chapter of this 
guide
• Try the in-console guided tutorial Create a simple web app by doing the following:
1.
Open the functions page of the Lambda console.
2.
Open the help panel by choosing the icon in the top right corner of the screen.
3.
Select Tutorials.
4.
In Create a simple web app, choose Start tutorial.
API Gateway
Get started with Lambda and API Gateway with the following resources
• Follow the tutorial Using Lambda with API Gateway to create a REST API integrated with a 
backend Lambda function.
• Learn more about the diﬀerent kinds of API oﬀered by API Gateway in the following sections 
of the Amazon API Gateway Developer Guide:
• API Gateway REST APIs
API Gateway vs function URLs
1272

AWS Lambda
Developer Guide
• API Gateway HTTP APIs
• API Gateway WebSocket APIs
• Try one or more of the examples in the Tutorials and workshops section of the Amazon API 
Gateway Developer Guide.
Using AWS Lambda with AWS Infrastructure Composer
AWS Infrastructure Composer is a visual builder for desiging modern applications on AWS. You 
design your application architecture by dragging, grouping, and connecting AWS services in a visual 
canvas. Infrastructure Composer creates infrastructure as code (IaC) templates from your design 
that you can deploy using AWS SAM or AWS CloudFormation.
Exporting a Lambda function to Infrastructure Composer
You can get started using Infrastructure Composer by creating a new project based on the 
conﬁguration of an existing Lambda function using the Lambda console. To export your function's 
conﬁguration and code to Infrastructure Composer to create a new project, do the following:
1.
Open the Functions page of the Lambda console.
2.
Select the function you want to use as a basis for your Infrastructure Composer project.
3.
In the Function overview pane, choose Export to Infrastructure Composer.
To export your function's conﬁguration and code to Infrastructure Composer, Lambda creates 
an Amazon S3 bucket in your account to temporarily store this data.
4.
In the dialog box, choose Conﬁrm and create project to accept the default name for this 
bucket and export your function's conﬁguration and code to Infrastructure Composer.
5.
(Optional) To choose another name for the Amazon S3 bucket that Lambda creates, enter a 
new name and choose Conﬁrm and create project. Amazon S3 bucket names must be globally 
unique and follow the bucket naming rules.
6.
To save your project and function ﬁles in Infrastructure Composer, activate local sync mode.
Infrastructure Composer
1273

AWS Lambda
Developer Guide
Note
If you've used the Export to Application Composer feature before and created an Amazon 
S3 bucket using the default name, Lambda can re-use this bucket if it still exists. Accept the 
default bucket name in the dialog box to re-use the existing bucket.
Amazon S3 transfer bucket conﬁguration
The Amazon S3 bucket that Lambda creates to transfer your function's conﬁguration automatically 
encrypts objects using the AES 256 encryption standard. Lambda also conﬁgures the bucket to 
use the bucket owner condition to ensure that only your AWS account is able to add objects to the 
bucket.
Lambda conﬁgures the bucket to automatically delete objects 10 days after they are uploaded. 
However, Lambda doesn't automaticaly delete the bucket itself. To delete the bucket from your 
AWS account, follow the instructions in Deleting a bucket. The default bucket name uses the preﬁx
lambdasam, a 10-digit alphanumeric string, and the AWS Region you created your function in:
lambdasam-06f22da95b-us-east-1
To avoid additional charges being added to your AWS account, we recommend that you delete 
the Amazon S3 bucket as soon as you have ﬁnished exporting your function to Infrastructure 
Composer.
Standard Amazon S3 pricing applies.
Required permissions
To use the Lambda integration with Infrastructure Composer feature, you need certain permissions 
to download an AWS SAM template and to write your function's conﬁguration to Amazon S3.
To download an AWS SAM template, you must have permission to use the following API actions:
• GetPolicy
• iam:GetPolicyVersion
• iam:GetRole
• iam:GetRolePolicy
Exporting a Lambda function to Infrastructure Composer
1274

AWS Lambda
Developer Guide
• iam:ListAttachedRolePolicies
• iam:ListRolePolicies
• iam:ListRoles
You can grant permission to use all of these actions by adding the AWSLambda_ReadOnlyAccess
AWS managed policy to your IAM user role.
For Lambda to write your function's conﬁguration to Amazon S3, you must have permission to use 
the following API actions:
• S3:PutObject
• S3:CreateBucket
• S3:PutBucketEncryption
• S3:PutBucketLifecycleConﬁguration
If you are unable to export your function's conﬁguration to Infrastructure Composer, check 
that your account has the required permissions for these operations. If you have the required 
permissions, but still cannot export your function's conﬁguration, check for any resource-based 
policies that might limit access to Amazon S3.
Other resources
For a more detailed tutorial on how to design a serverless application in Infrastructure Composer 
based on an existing Lambda function, see Infrastructure as code (IaC).
To use Infrastructure Composer and AWS SAM to design and deploy a complete serverless 
application using Lambda, you can also follow the AWS Infrastructure Composer tutorial in the
AWS Serverless Patterns Workshop.
Other resources
1275

AWS Lambda
Developer Guide
Using AWS Lambda with AWS CloudFormation
In an AWS CloudFormation template, you can specify a Lambda function as the target of a custom 
resource. Use custom resources to process parameters, retrieve conﬁguration values, or call other 
AWS services during stack lifecycle events.
The following example invokes a function that's deﬁned elsewhere in the template.
Example – Custom resource deﬁnition
Resources: 
  primerinvoke: 
    Type: AWS::CloudFormation::CustomResource
    Version: "1.0" 
    Properties: 
       ServiceToken: !GetAtt primer.Arn 
      FunctionName: !Ref randomerror
The service token is the Amazon Resource Name (ARN) of the function that AWS CloudFormation 
invokes when you create, update, or delete the stack. You can also include additional properties like
FunctionName, which AWS CloudFormation passes to your function as is.
AWS CloudFormation invokes your Lambda function asynchronously with an event that includes a 
callback URL.
Example – AWS CloudFormation message event
{ 
    "RequestType": "Create", 
    "ServiceToken": "arn:aws:lambda:us-east-1:123456789012:function:lambda-error-
processor-primer-14ROR2T3JKU66", 
    "ResponseURL": "https://cloudformation-custom-resource-response-useast1.s3-us-
east-1.amazonaws.com/arn%3Aaws%3Acloudformation%3Aus-east-1%3A123456789012%3Astack/
lambda-error-processor/1134083a-2608-1e91-9897-022501a2c456%7Cprimerinvoke
%7C5d478078-13e9-baf0-464a-7ef285ecc786?
AWSAccessKeyId=AKIAIOSFODNN7EXAMPLE&Expires=1555451971&Signature=28UijZePE5I4dvukKQqM
%2F9Rf1o4%3D", 
    "StackId": "arn:aws:cloudformation:us-east-1:123456789012:stack/lambda-error-
processor/1134083a-2608-1e91-9897-022501a2c456", 
    "RequestId": "5d478078-13e9-baf0-464a-7ef285ecc786", 
    "LogicalResourceId": "primerinvoke", 
    "ResourceType": "AWS::CloudFormation::CustomResource", 
CloudFormation
1276

AWS Lambda
Developer Guide
    "ResourceProperties": { 
        "ServiceToken": "arn:aws:lambda:us-east-1:123456789012:function:lambda-error-
processor-primer-14ROR2T3JKU66", 
        "FunctionName": "lambda-error-processor-randomerror-ZWUC391MQAJK" 
    }
}
The function is responsible for returning a response to the callback URL that indicates success or 
failure. For the full response syntax, see Custom resource response objects.
Example – AWS CloudFormation custom resource response
{ 
    "Status": "SUCCESS", 
    "PhysicalResourceId": "2019/04/18/[$LATEST]b3d1bfc65f19ec610654e4d9b9de47a0", 
    "StackId": "arn:aws:cloudformation:us-east-1:123456789012:stack/lambda-error-
processor/1134083a-2608-1e91-9897-022501a2c456", 
    "RequestId": "5d478078-13e9-baf0-464a-7ef285ecc786", 
    "LogicalResourceId": "primerinvoke"
}
AWS CloudFormation provides a library called cfn-response that handles sending the 
response. If you deﬁne your function within a template, you can require the library by name. AWS 
CloudFormation then adds the library to the deployment package that it creates for the function.
If your function that a Custom Resource uses has an Elastic Network Interface attached to it, add 
the following resources to the VPC policy where region is the Region the function is in without 
the dashes. For example, us-east-1 is useast1. This will allow the Custom Resource to respond 
to the callback URL that sends a signal back to the AWS CloudFormation stack.
arn:aws:s3:::cloudformation-custom-resource-response-region",
"arn:aws:s3:::cloudformation-custom-resource-response-region/*",
The following example function invokes a second function. If the call succeeds, the function sends 
a success response to AWS CloudFormation, and the stack update continues. The template uses the
AWS::Serverless::Function resource type provided by AWS Serverless Application Model.
Example – Custom resource function
Transform: 'AWS::Serverless-2016-10-31'
CloudFormation
1277

AWS Lambda
Developer Guide
Resources: 
  primer: 
    Type: AWS::Serverless::Function
    Properties: 
      Handler: index.handler 
      Runtime: nodejs16.x 
      InlineCode: | 
        var aws = require('aws-sdk'); 
         var response = require('cfn-response');
        exports.handler = function(event, context) { 
            // For Delete requests, immediately send a SUCCESS response. 
            if (event.RequestType == "Delete") { 
                response.send(event, context, "SUCCESS"); 
                return; 
            } 
            var responseStatus = "FAILED"; 
            var responseData = {}; 
            var functionName = event.ResourceProperties.FunctionName 
            var lambda = new aws.Lambda(); 
            lambda.invoke({ FunctionName: functionName }, function(err, invokeResult) { 
                if (err) { 
                    responseData = {Error: "Invoke call failed"}; 
                    console.log(responseData.Error + ":\n", err); 
                } 
                else responseStatus = "SUCCESS"; 
                response.send(event, context, responseStatus, responseData); 
            }); 
        }; 
      Description: Invoke a function to create a log stream. 
      MemorySize: 128 
      Timeout: 8 
      Role: !GetAtt role.Arn 
      Tracing: Active
If the function that the custom resource invokes isn't deﬁned in a template, you can get the source 
code for cfn-response from cfn-response module in the AWS CloudFormation User Guide.
For more information about custom resources, see Custom resources in the AWS CloudFormation 
User Guide.
CloudFormation
1278

AWS Lambda
Developer Guide
Process Amazon DocumentDB events with Lambda
You can use a Lambda function to process events in an Amazon DocumentDB (with MongoDB 
compatibility) change stream by conﬁguring an Amazon DocumentDB cluster as an event source. 
Then, you can automate event-driven workloads by invoking your Lambda function each time that 
data changes with your Amazon DocumentDB cluster.
Note
Lambda supports version 4.0 and 5.0 of Amazon DocumentDB only. Lambda doesn't 
support version 3.6.
Also, for event source mappings, Lambda supports instance-based clusters and regional 
clusters only. Lambda doesn't support  elastic clusters or  global clusters. This limitation 
doesn't apply when using Lambda as a client to connect to Amazon DocumentDB. Lambda 
can connect to all cluster types to perform CRUD operations.
Lambda processes events from Amazon DocumentDB change streams sequentially in the order in 
which they arrive. Because of this, your function can handle only one concurrent invocation from 
Amazon DocumentDB at a time. To monitor your function, you can track its concurrency metrics.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
Topics
• Example Amazon DocumentDB event
• Prerequisites and permissions
• Conﬁgure network security
• Creating an Amazon DocumentDB event source mapping (console)
• Creating an Amazon DocumentDB event source mapping (SDK or CLI)
• Polling and stream starting positions
Amazon DocumentDB
1279

AWS Lambda
Developer Guide
• Monitoring your Amazon DocumentDB event source
• Tutorial: Using AWS Lambda with Amazon DocumentDB Streams
Example Amazon DocumentDB event
{ 
    "eventSourceArn": "arn:aws:rds:us-
east-1:123456789012:cluster:canaryclusterb2a659a2-qo5tcmqkcl03", 
    "events": [ 
        { 
            "event": { 
                "_id": { 
                    "_data": "0163eeb6e7000000090100000009000041e1" 
                }, 
                "clusterTime": { 
                    "$timestamp": { 
                        "t": 1676588775, 
                        "i": 9 
                    } 
                }, 
                "documentKey": { 
                    "_id": { 
                        "$oid": "63eeb6e7d418cd98afb1c1d7" 
                    } 
                }, 
                "fullDocument": { 
                    "_id": { 
                        "$oid": "63eeb6e7d418cd98afb1c1d7" 
                    }, 
                    "anyField": "sampleValue" 
                }, 
                "ns": { 
                    "db": "test_database", 
                    "coll": "test_collection" 
                }, 
                "operationType": "insert" 
            } 
        } 
    ], 
    "eventSource": "aws:docdb"
}
Example Amazon DocumentDB event
1280

AWS Lambda
Developer Guide
For more information about the events in this example and their shapes, see Change Events on the 
MongoDB Documentation website.
Prerequisites and permissions
Before you can use Amazon DocumentDB as an event source for your Lambda function, note the 
following prerequisites. You must:
• Have an existing Amazon DocumentDB cluster in the same AWS account and AWS Region 
as your function. If you don't have an existing cluster, you can create one by following the 
steps in Get Started with Amazon DocumentDB in the Amazon DocumentDB Developer Guide. 
Alternatively, the ﬁrst set of steps in Tutorial: Using AWS Lambda with Amazon DocumentDB 
Streams guide you through creating an Amazon DocumentDB cluster with all the necessary 
prerequisites.
• Allow Lambda to access the Amazon Virtual Private Cloud (Amazon VPC) resources associated 
with your Amazon DocumentDB cluster. For more information, see Conﬁgure network security.
• Enable TLS on your Amazon DocumentDB cluster. This is the default setting. If you disable TLS, 
then Lambda cannot communicate with your cluster.
• Activate change streams on your Amazon DocumentDB cluster. For more information, see
Using Change Streams with Amazon DocumentDB in the Amazon DocumentDB Developer Guide.
• Provide Lambda with credentials to access your Amazon DocumentDB cluster. When setting 
up the event source, provide the AWS Secrets Manager key that contains the authentication 
details (username and password) required to access your cluster. To provide this key during setup, 
do either of the following:
• If you're using the Lambda console for setup, then provide the key in the Secrets manager key
ﬁeld.
• If you're using the AWS Command Line Interface (AWS CLI) for setup, then provide this key 
in the source-access-configurations option. You can include this option with either 
the create-event-source-mapping command or the update-event-source-mapping
command. For example:
aws lambda create-event-source-mapping \ 
    ... 
    --source-access-configurations  
 '[{"Type":"BASIC_AUTH","URI":"arn:aws:secretsmanager:us-
west-2:123456789012:secret:DocDBSecret-AbC4E6"}]' \ 
    ...
Prerequisites and permissions
1281

AWS Lambda
Developer Guide
• Grant Lambda permissions to manage resources related to your Amazon DocumentDB 
stream. Manually add the following permissions to your function's execution role:
• rds:DescribeDBClusters
• rds:DescribeDBClusterParameters
• rds:DescribeDBSubnetGroups
• ec2:CreateNetworkInterface
• ec2:DescribeNetworkInterfaces
• ec2:DescribeVpcs
• ec2:DeleteNetworkInterface
• ec2:DescribeSubnets
• ec2:DescribeSecurityGroups
• kms:Decrypt
• secretsmanager:GetSecretValue
• Keep the size of Amazon DocumentDB change stream events that you send to Lambda 
under 6 MB. Lambda supports payload sizes of up to 6 MB. If your change stream tries to 
send Lambda an event larger than 6 MB, then Lambda drops the message and emits the
OversizedRecordCount metric. Lambda emits all metrics on a best-eﬀort basis.
Note
While Lambda functions typically have a maximum timeout limit of 15 minutes, event 
source mappings for Amazon MSK, self-managed Apache Kafka, Amazon DocumentDB, and 
Amazon MQ for ActiveMQ and RabbitMQ only support functions with maximum timeout 
limits of 14 minutes. This constraint ensures that the event source mapping can properly 
handle function errors and retries.
Conﬁgure network security
To give Lambda full access to Amazon DocumentDB through your event source mapping, either 
your cluster must use a public endpoint (public IP address), or you must provide access to the 
Amazon VPC you created the cluster in.
Conﬁgure network security
1282

AWS Lambda
Developer Guide
When you use Amazon DocumentDB with Lambda, create AWS PrivateLink VPC endpoints that 
provide your function access to the resources in your Amazon VPC.
Note
AWS PrivateLink VPC endpoints are required for functions with event source mappings that 
use the default (on-demand) mode for event pollers. If your event source mapping uses 
provisioned mode, you don't need to conﬁgure AWS PrivateLink VPC endpoints.
Create an endpoint to provide access to the following resources:
• Lambda — Create an endpoint for the Lambda service principal.
• AWS STS — Create an endpoint for the AWS STS in order for a service principal to assume a role 
on your behalf.
• Secrets Manager — If your cluster uses Secrets Manager to store credentials, create an endpoint 
for Secrets Manager.
Alternatively, conﬁgure a NAT gateway on each public subnet in the Amazon VPC. For more 
information, see the section called “Internet access for VPC functions”.
When you create an event source mapping for Amazon DocumentDB, Lambda checks whether 
Elastic Network Interfaces (ENIs) are already present for the subnets and security groups 
conﬁgured for your Amazon VPC. If Lambda ﬁnds existing ENIs, it attempts to re-use them. 
Otherwise, Lambda creates new ENIs to connect to the event source and invoke your function.
Note
Lambda functions always run inside VPCs owned by the Lambda service. Your function's 
VPC conﬁguration does not aﬀect the event source mapping. Only the networking 
conﬁguration of the event source's determines how Lambda connects to your event source.
Conﬁgure the security groups for the Amazon VPC containing your cluster. By default, Amazon 
DocumentDB uses the following ports: 27017.
Conﬁgure network security
1283

AWS Lambda
Developer Guide
• Inbound rules – Allow all traﬃc on the default broker port for the security group associated 
with your event source. Alternatively, you can use a self-referencing security group rule to allow 
access from instances within the same security group.
• Outbound rules – Allow all traﬃc on port 443 for external destinations if your function needs to 
communicate with AWS services. Alternatively, you can also use a self-referencing security group 
rule to limit access to the broker if you don't need to communicate with other AWS services.
• Amazon VPC endpoint inbound rules — If you are using an Amazon VPC endpoint, the security 
group associated with your Amazon VPC endpoint must allow inbound traﬃc on port 443 from 
the cluster security group.
If your cluster uses authentication, you can also restrict the endpoint policy for the Secrets 
Manager endpoint. To call the Secrets Manager API, Lambda uses your function role, not the 
Lambda service principal.
Example VPC endpoint policy — Secrets Manager endpoint
{ 
      "Statement": [ 
          { 
              "Action": "secretsmanager:GetSecretValue", 
              "Effect": "Allow", 
              "Principal": { 
                  "AWS": [ 
                      "arn:aws::iam::123456789012:role/my-role" 
                  ] 
              }, 
              "Resource": "arn:aws::secretsmanager:us-west-2:123456789012:secret:my-
secret" 
          } 
      ] 
  }
When you use Amazon VPC endpoints, AWS routes your API calls to invoke your function using 
the endpoint's Elastic Network Interface (ENI). The Lambda service principal needs to call
lambda:InvokeFunction on any roles and functions that use those ENIs.
By default, Amazon VPC endpoints have open IAM policies that allow broad access to resources. 
Best practice is to restrict these policies to perform the needed actions using that endpoint. 
To ensure that your event source mapping is able to invoke your Lambda function, the VPC 
Conﬁgure network security
1284

AWS Lambda
Developer Guide
endpoint policy must allow the Lambda service principal to call sts:AssumeRole and
lambda:InvokeFunction. Restricting your VPC endpoint policies to allow only API calls 
originating within your organization prevents the event source mapping from functioning properly, 
so "Resource": "*" is required in these policies.
The following example VPC endpoint policies show how to grant the required access to the 
Lambda service principal for the AWS STS and Lambda endpoints.
Example VPC Endpoint policy — AWS STS endpoint
{ 
      "Statement": [ 
          { 
              "Action": "sts:AssumeRole", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
      ] 
    }
Example VPC Endpoint policy — Lambda endpoint
{ 
      "Statement": [ 
          { 
              "Action": "lambda:InvokeFunction", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
      ] 
  }
Conﬁgure network security
1285

AWS Lambda
Developer Guide
Creating an Amazon DocumentDB event source mapping (console)
For a Lambda function to read from an Amazon DocumentDB cluster's change stream, create an
event source mapping. This section describes how to do this from the Lambda console. For AWS 
SDK and AWS CLI instructions, see the section called “Creating an Amazon DocumentDB event 
source mapping (SDK or CLI)”.
To create an Amazon DocumentDB event source mapping (console)
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Under Function overview, choose Add trigger.
4.
Under Trigger conﬁguration, in the dropdown list, choose DocumentDB.
5.
Conﬁgure the required options, and then choose Add.
Lambda supports the following options for Amazon DocumentDB event sources:
• DocumentDB cluster – Select an Amazon DocumentDB cluster.
• Activate trigger – Choose whether you want to activate the trigger immediately. If you select 
this check box, then your function immediately starts receiving traﬃc from the speciﬁed Amazon 
DocumentDB change stream upon creation of the event source mapping. We recommend that 
you clear the check box to create the event source mapping in a deactivated state for testing. 
After creation, you can activate the event source mapping at any time.
• Database name – Enter the name of a database within the cluster to consume.
• (Optional) Collection name – Enter the name of a collection within the database to consume. 
If you don't specify a collection, then Lambda listens to all events from each collection in the 
database.
• Batch size – Set the maximum number of messages to retrieve in a single batch, up to 10,000. 
The default batch size is 100.
• Starting position – Choose the position in the stream to start reading records from.
• Latest – Process only new records that are added to the stream. Your function starts 
processing records only after Lambda ﬁnishes creating your event source. This means that 
some records may be dropped until your event source is created successfully.
• Trim horizon – Process all records in the stream. Lambda uses the log retention duration of 
your cluster to determine where to start reading events from. Speciﬁcally, Lambda starts 
Creating an Amazon DocumentDB event source mapping (console)
1286

AWS Lambda
Developer Guide
reading from current_time - log_retention_duration. Your change stream must 
already be active before this timestamp for Lambda to read all events properly.
• At timestamp – Process records starting from a speciﬁc time. Your change stream must 
already be active before the speciﬁed timestamp for Lambda to read all events properly.
• Authentication – Choose the authentication method for accessing the brokers in your cluster.
• BASIC_AUTH – With basic authentication, you must provide the Secrets Manager key that 
contains the credentials to access your cluster.
• Secrets Manager key – Choose the Secrets Manager key that contains the authentication details 
(username and password) required to access your Amazon DocumentDB cluster.
• (Optional) Batch window – Set the maximum amount of time in seconds to gather records 
before invoking your function, up to 300.
• (Optional) Full document conﬁguration – For document update operations, choose what you 
want to send to the stream. The default value is Default, which means that for each change 
stream event, Amazon DocumentDB sends only a delta describing the changes made. For more 
information about this ﬁeld, see FullDocument in the MongoDB Javadoc API documentation.
• Default – Lambda sends only a partial document describing the changes made.
• UpdateLookup – Lambda sends a delta describing the changes, along with a copy of the entire 
document.
Creating an Amazon DocumentDB event source mapping (SDK or CLI)
To create or manage an Amazon DocumentDB event source mapping with an AWS SDK, you can 
use the following API operations:
• CreateEventSourceMapping
• ListEventSourceMappings
• GetEventSourceMapping
• UpdateEventSourceMapping
• DeleteEventSourceMapping
To create the event source mapping with the AWS CLI, use the create-event-source-mapping
command. The following example uses this command to map a function named my-function
to an Amazon DocumentDB change stream. The event source is speciﬁed by an Amazon Resource 
Name (ARN), with a batch size of 500, starting from the timestamp in Unix time. The command 
Creating an Amazon DocumentDB event source mapping (SDK or CLI)
1287

AWS Lambda
Developer Guide
also speciﬁes the Secrets Manager key that Lambda uses to connect to Amazon DocumentDB. 
Additionally, it includes document-db-event-source-config parameters that specify the 
database and the collection to read from.
aws lambda create-event-source-mapping --function-name my-function \ 
    --event-source-arn arn:aws:rds:us-west-2:123456789012:cluster:privatecluster7de2-
epzcyvu4pjoy 
    --batch-size 500 \ 
    --starting-position AT_TIMESTAMP \ 
    --starting-position-timestamp 1541139109 \ 
    --source-access-configurations 
 '[{"Type":"BASIC_AUTH","URI":"arn:aws:secretsmanager:us-
east-1:123456789012:secret:DocDBSecret-BAtjxi"}]' \ 
    --document-db-event-source-config '{"DatabaseName":"test_database", 
 "CollectionName": "test_collection"}' \
You should see output that looks like this:
{ 
    "UUID": "2b733gdc-8ac3-cdf5-af3a-1827b3b11284", 
    "BatchSize": 500, 
    "DocumentDBEventSourceConfig": { 
        "CollectionName": "test_collection", 
        "DatabaseName": "test_database", 
        "FullDocument": "Default" 
    }, 
    "MaximumBatchingWindowInSeconds": 0, 
    "EventSourceArn": "arn:aws:rds:us-west-2:123456789012:cluster:privatecluster7de2-
epzcyvu4pjoy", 
    "FunctionArn": "arn:aws:lambda:us-west-2:123456789012:function:my-function", 
    "LastModified": 1541348195.412, 
    "LastProcessingResult": "No records processed", 
    "State": "Creating", 
    "StateTransitionReason": "User action"
}
After creation, you can use the update-event-source-mapping command to update the 
settings for your Amazon DocumentDB event source. The following example updates the batch size 
to 1,000 and the batch window to 10 seconds. For this command, you need the UUID of your event 
source mapping, which you can retrieve using the list-event-source-mapping command or 
the Lambda console.
Creating an Amazon DocumentDB event source mapping (SDK or CLI)
1288

AWS Lambda
Developer Guide
aws lambda update-event-source-mapping --function-name my-function \ 
    --uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \ 
    --batch-size 1000 \ 
    --batch-window 10
You should see this output that looks like this:
{ 
    "UUID": "2b733gdc-8ac3-cdf5-af3a-1827b3b11284", 
    "BatchSize": 500, 
    "DocumentDBEventSourceConfig": { 
        "CollectionName": "test_collection", 
        "DatabaseName": "test_database", 
        "FullDocument": "Default" 
    }, 
    "MaximumBatchingWindowInSeconds": 0, 
    "EventSourceArn": "arn:aws:rds:us-west-2:123456789012:cluster:privatecluster7de2-
epzcyvu4pjoy", 
    "FunctionArn": "arn:aws:lambda:us-west-2:123456789012:function:my-function", 
    "LastModified": 1541359182.919, 
    "LastProcessingResult": "OK", 
    "State": "Updating", 
    "StateTransitionReason": "User action"
}
Lambda updates settings asynchronously, so you may not see these changes in the output until 
the process completes. To view the current settings of your event source mapping, use the get-
event-source-mapping command.
aws lambda get-event-source-mapping --uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b
You should see this output that looks like this:
{ 
    "UUID": "2b733gdc-8ac3-cdf5-af3a-1827b3b11284", 
    "DocumentDBEventSourceConfig": { 
        "CollectionName": "test_collection", 
        "DatabaseName": "test_database", 
        "FullDocument": "Default" 
    }, 
    "BatchSize": 1000, 
Creating an Amazon DocumentDB event source mapping (SDK or CLI)
1289

AWS Lambda
Developer Guide
    "MaximumBatchingWindowInSeconds": 10, 
    "EventSourceArn": "arn:aws:rds:us-west-2:123456789012:cluster:privatecluster7de2-
epzcyvu4pjoy", 
    "FunctionArn": "arn:aws:lambda:us-west-2:123456789012:function:my-function", 
    "LastModified": 1541359182.919, 
    "LastProcessingResult": "OK", 
    "State": "Enabled", 
    "StateTransitionReason": "User action"
}
To delete your Amazon DocumentDB event source mapping, use the delete-event-source-
mapping command.
aws lambda delete-event-source-mapping \ 
    --uuid 2b733gdc-8ac3-cdf5-af3a-1827b3b11284
Polling and stream starting positions
Be aware that stream polling during event source mapping creation and updates is eventually 
consistent.
• During event source mapping creation, it may take several minutes to start polling events from 
the stream.
• During event source mapping updates, it may take several minutes to stop and restart polling 
events from the stream.
This behavior means that if you specify LATEST as the starting position for the stream, the event 
source mapping could miss events during creation or updates. To ensure that no events are missed, 
specify the stream starting position as TRIM_HORIZON or AT_TIMESTAMP.
Monitoring your Amazon DocumentDB event source
To help you monitor your Amazon DocumentDB event source, Lambda emits the IteratorAge
metric when your function ﬁnishes processing a batch of records. Iterator age is the diﬀerence 
between the timestamp of the most recent event and the current timestamp. Essentially, the
IteratorAge metric indicates how old the last processed record in the batch is. If your function is 
currently processing new events, then you can use the iterator age to estimate the latency between 
when a record is added and when your function processes it. An increasing trend in IteratorAge
Polling and stream starting positions
1290

AWS Lambda
Developer Guide
can indicate issues with your function. For more information, see Using CloudWatch metrics with 
Lambda.
Amazon DocumentDB change streams aren't optimized to handle large time gaps between events. 
If your Amazon DocumentDB event source doesn't receive any events for an extended period of 
time, Lambda may disable the event source mapping. The length of this time period can vary from 
a few weeks to a few months depending on cluster size and other workloads.
Lambda supports payloads of up to 6 MB. However, Amazon DocumentDB change stream events 
can be up to 16 MB in size. If your change stream tries to send Lambda a change stream event 
larger than 6 MB, then Lambda drops the message and emits the OversizedRecordCount metric. 
Lambda emits all metrics on a best-eﬀort basis.
Tutorial: Using AWS Lambda with Amazon DocumentDB Streams
In this tutorial, you create a basic Lambda function that consumes events from an Amazon 
DocumentDB (with MongoDB compatibility) change stream. To complete this tutorial, you will go 
through the following stages:
• Set up your Amazon DocumentDB cluster, connect to it, and activate change streams on it.
• Create your Lambda function, and conﬁgure your Amazon DocumentDB cluster as an event 
source for your function.
• Test the setup by inserting items into your Amazon DocumentDB database.
Create the Amazon DocumentDB cluster
1.
Open the Amazon DocumentDB console. Under Clusters, choose Create.
2.
Create a cluster with the following conﬁguration:
• For Cluster type, choose Instance-based cluster. This is the default option.
• Under Cluster conﬁguration, make sure that Engine version 5.0.0 is selected. This is the 
default option.
• Under Instance conﬁguration:
• For DB instance class, select Memory optimized classes. This is the default option.
• For Number of regular replica instances, choose 1.
• For Instance class, use the default selection.
Tutorial
1291

AWS Lambda
Developer Guide
• Under Authentication, enter a username for the primary user, and then choose Self 
managed. Enter a password, then conﬁrm it.
• Keep all other default settings.
3.
Choose Create cluster.
Create the secret in Secrets Manager
While Amazon DocumentDB is creating your cluster, create an AWS Secrets Manager secret to store 
your database credentials. You'll provide this secret when you create the Lambda event source 
mapping in a later step.
To create the secret in Secrets Manager
1.
Open the Secrets Manager console and choose Store a new secret.
2.
For Choose secret type, choose the following options:
• Under Basic details:
• Secret type: Credentials for your Amazon DocumentDB database
• Under Credentials, enter the same username and password that you used to create your 
Amazon DocumentDB cluster.
• Database: Choose your Amazon DocumentDB cluster.
• Choose Next.
3.
For Conﬁgure secret, choose the following options:
• Secret name: DocumentDBSecret
• Choose Next.
4.
Choose Next.
5.
Choose Store.
6.
Refresh the console to verify that you successfully stored the DocumentDBSecret secret.
Note the Secret ARN. You’ll need it in a later step.
Tutorial
1292

AWS Lambda
Developer Guide
Connect to the cluster
Connect to your Amazon DocumentDB cluster using AWS CloudShell
1.
On the Amazon DocumentDB management console, under Clusters, locate the cluster you 
created. Choose your cluster by clicking the check box next to it.
2.
Choose Connect to cluster. The CloudShell Run command screen appears.
3.
In the New environment name ﬁeld, enter a unique name, such as "test" and choose Create 
and run.
4.
When prompted, enter your password. When the prompt becomes rs0 [direct: primary] 
<env-name>>, you are successfully connected to your Amazon DocumentDB cluster.
Activate change streams
For this tutorial, you’ll track changes to the products collection of the docdbdemo database in 
your Amazon DocumentDB cluster. You do this by activating change streams.
To create a new database within your cluster
1.
Run the following command to create a new database called docdbdemo:
use docdbdemo
2.
In the terminal window, use the following command to insert a record into docdbdemo:
db.products.insertOne({"hello":"world"})
You should see an output like this:
{ 
  acknowledged: true, 
  insertedId: ObjectId('67f85066ca526410fd531d59')
}
3.
Next, activate change streams on the products collection of the docdbdemo database using 
the following command:
db.adminCommand({modifyChangeStreams: 1, 
    database: "docdbdemo", 
Tutorial
1293

AWS Lambda
Developer Guide
    collection: "products",  
    enable: true});
You should see output that looks like this:
{ "ok" : 1, "operationTime" : Timestamp(1680126165, 1) }
Create interface VPC endpoints
Next, create interface VPC endpoints to ensure that Lambda and Secrets Manager (used later to 
store our cluster access credentials) can connect to your default VPC.
To create interface VPC endpoints
1.
Open the VPC console. In the left menu, under Virtual private cloud, choose Endpoints.
2.
Choose Create endpoint. Create an endpoint with the following conﬁguration:
• For Name tag, enter lambda-default-vpc.
• For Service category, choose AWS services.
• For Services, enter lambda in the search box. Choose the service with format
com.amazonaws.<region>.lambda.
• For VPC, choose the VPC that your Amazon DocumentDB cluster is in. This is typically the
default VPC.
• For Subnets, check the boxes next to each availability zone. Choose the correct subnet ID for 
each availability zone.
• For IP address type, select IPv4.
• For Security groups, choose the security group that your Amazon DocumentDB cluster uses. 
This is typically the default security group.
• Keep all other default settings.
• Choose Create endpoint.
3.
Again, choose Create endpoint. Create an endpoint with the following conﬁguration:
• For Name tag, enter secretsmanager-default-vpc.
• For Service category, choose AWS services.
Tutorial
1294

AWS Lambda
Developer Guide
• For Services, enter secretsmanager in the search box. Choose the service with format
com.amazonaws.<region>.secretsmanager.
• For VPC, choose the VPC that your Amazon DocumentDB cluster is in. This is typically the
default VPC.
• For Subnets, check the boxes next to each availability zone. Choose the correct subnet ID for 
each availability zone.
• For IP address type, select IPv4.
• For Security groups, choose the security group that your Amazon DocumentDB cluster uses. 
This is typically the default security group.
• Keep all other default settings.
• Choose Create endpoint.
This completes the cluster setup portion of this tutorial.
Create the execution role
In the next set of steps, you’ll create your Lambda function. First, you need to create the execution 
role that gives your function permission to access your cluster. You do this by creating an IAM 
policy ﬁrst, then attaching this policy to an IAM role.
To create IAM policy
1.
Open the Policies page in the IAM console and choose Create policy.
2.
Choose the JSON tab. In the following policy, replace the Secrets Manager resource ARN in 
the ﬁnal line of the statement with your secret ARN from earlier, and copy the policy into the 
editor.
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Sid": "LambdaESMNetworkingAccess", 
            "Effect": "Allow", 
            "Action": [ 
                "ec2:CreateNetworkInterface", 
Tutorial
1295

AWS Lambda
Developer Guide
                "ec2:DescribeNetworkInterfaces", 
                "ec2:DescribeVpcs", 
                "ec2:DeleteNetworkInterface", 
                "ec2:DescribeSubnets", 
                "ec2:DescribeSecurityGroups", 
                "kms:Decrypt" 
            ], 
            "Resource": "*" 
        }, 
        { 
            "Sid": "LambdaDocDBESMAccess", 
            "Effect": "Allow", 
            "Action": [ 
                "rds:DescribeDBClusters", 
                "rds:DescribeDBClusterParameters", 
                "rds:DescribeDBSubnetGroups" 
            ], 
            "Resource": "*" 
        }, 
        { 
            "Sid": "LambdaDocDBESMGetSecretValueAccess", 
            "Effect": "Allow", 
            "Action": [ 
                "secretsmanager:GetSecretValue" 
            ], 
            "Resource": "arn:aws:secretsmanager:us-
east-1:123456789012:secret:DocumentDBSecret" 
        } 
    ]
}
3.
Choose Next: Tags, then choose Next: Review.
4.
For Name, enter AWSDocumentDBLambdaPolicy.
5.
Choose Create policy.
To create the IAM role
1.
Open the Roles page in the IAM console and choose Create role.
2.
For Select trusted entity, choose the following options:
• Trusted entity type: AWS service
Tutorial
1296

AWS Lambda
Developer Guide
• Service or use case: Lambda
• Choose Next.
3.
For Add permissions, choose the AWSDocumentDBLambdaPolicy policy you just created, as 
well as the AWSLambdaBasicExecutionRole to give your function permissions to write to 
Amazon CloudWatch Logs.
4.
Choose Next.
5.
For Role name, enter AWSDocumentDBLambdaExecutionRole.
6.
Choose Create role.
Create the Lambda function
This tutorial uses the Python 3.13 runtime, but we’ve also provided example code ﬁles for other 
runtimes. You can select the tab in the following box to see the code for the runtime you’re 
interested in.
The code receives an Amazon DocumentDB event input and processes the message that it contains.
To create the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Choose Author from scratch
4.
Under Basic information, do the following:
a.
For Function name, enter ProcessDocumentDBRecords
b.
For Runtime, choose Python 3.13.
c.
For Architecture, choose x86_64.
5.
In the Change default execution role tab, do the following:
a.
Expand the tab, then choose Use an existing role.
b.
Select the AWSDocumentDBLambdaExecutionRole you created earlier.
6.
Choose Create function.
Tutorial
1297

AWS Lambda
Developer Guide
To deploy the function code
1.
Choose the Python tab in the following box and copy the code.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using .NET.
using Amazon.Lambda.Core;
using System.Text.Json;
using System;
using System.Collections.Generic;
using System.Text.Json.Serialization;
//Assembly attribute to enable the Lambda function's JSON input to be 
 converted into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJson
namespace LambdaDocDb;
public class Function
{ 
     
     /// <summary> 
    /// Lambda function entry point to process Amazon DocumentDB events. 
    /// </summary> 
    /// <param name="event">The Amazon DocumentDB event.</param> 
    /// <param name="context">The Lambda context object.</param> 
    /// <returns>A string to indicate successful processing.</returns> 
    public string FunctionHandler(Event evnt, ILambdaContext context) 
    { 
         
        foreach (var record in evnt.Events) 
        { 
Tutorial
1298

AWS Lambda
Developer Guide
            ProcessDocumentDBEvent(record, context); 
        } 
        return "OK"; 
    } 
     private void ProcessDocumentDBEvent(DocumentDBEventRecord record, 
 ILambdaContext context) 
    { 
         
        var eventData = record.Event; 
        var operationType = eventData.OperationType; 
        var databaseName = eventData.Ns.Db; 
        var collectionName = eventData.Ns.Coll; 
        var fullDocument = JsonSerializer.Serialize(eventData.FullDocument, 
 new JsonSerializerOptions { WriteIndented = true }); 
        context.Logger.LogLine($"Operation type: {operationType}"); 
        context.Logger.LogLine($"Database: {databaseName}"); 
        context.Logger.LogLine($"Collection: {collectionName}"); 
        context.Logger.LogLine($"Full document:\n{fullDocument}"); 
    } 
    public class Event 
    { 
        [JsonPropertyName("eventSourceArn")] 
        public string EventSourceArn { get; set; } 
        [JsonPropertyName("events")] 
        public List<DocumentDBEventRecord> Events { get; set; } 
        [JsonPropertyName("eventSource")] 
        public string EventSource { get; set; } 
    } 
    public class DocumentDBEventRecord 
    { 
        [JsonPropertyName("event")] 
        public EventData Event { get; set; } 
    } 
    public class EventData 
Tutorial
1299

AWS Lambda
Developer Guide
    { 
        [JsonPropertyName("_id")] 
        public IdData Id { get; set; } 
        [JsonPropertyName("clusterTime")] 
        public ClusterTime ClusterTime { get; set; } 
        [JsonPropertyName("documentKey")] 
        public DocumentKey DocumentKey { get; set; } 
        [JsonPropertyName("fullDocument")] 
        public Dictionary<string, object> FullDocument { get; set; } 
        [JsonPropertyName("ns")] 
        public Namespace Ns { get; set; } 
        [JsonPropertyName("operationType")] 
        public string OperationType { get; set; } 
    } 
    public class IdData 
    { 
        [JsonPropertyName("_data")] 
        public string Data { get; set; } 
    } 
    public class ClusterTime 
    { 
        [JsonPropertyName("$timestamp")] 
        public Timestamp Timestamp { get; set; } 
    } 
    public class Timestamp 
    { 
        [JsonPropertyName("t")] 
        public long T { get; set; } 
        [JsonPropertyName("i")] 
        public int I { get; set; } 
    } 
    public class DocumentKey 
    { 
        [JsonPropertyName("_id")] 
Tutorial
1300

AWS Lambda
Developer Guide
        public Id Id { get; set; } 
    } 
    public class Id 
    { 
        [JsonPropertyName("$oid")] 
        public string Oid { get; set; } 
    } 
    public class Namespace 
    { 
        [JsonPropertyName("db")] 
        public string Db { get; set; } 
        [JsonPropertyName("coll")] 
        public string Coll { get; set; } 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using Go.
package main
import ( 
 "context" 
 "encoding/json" 
 "fmt" 
 "github.com/aws/aws-lambda-go/lambda"
Tutorial
1301

AWS Lambda
Developer Guide
)
type Event struct { 
 Events []Record `json:"events"`
}
type Record struct { 
 Event struct { 
  OperationType string `json:"operationType"` 
  NS            struct { 
   DB   string `json:"db"` 
   Coll string `json:"coll"` 
  } `json:"ns"` 
  FullDocument interface{} `json:"fullDocument"` 
 } `json:"event"`
}
func main() { 
 lambda.Start(handler)
}
func handler(ctx context.Context, event Event) (string, error) { 
 fmt.Println("Loading function") 
 for _, record := range event.Events { 
  logDocumentDBEvent(record) 
 } 
 return "OK", nil
}
func logDocumentDBEvent(record Record) { 
 fmt.Printf("Operation type: %s\n", record.Event.OperationType) 
 fmt.Printf("db: %s\n", record.Event.NS.DB) 
 fmt.Printf("collection: %s\n", record.Event.NS.Coll) 
 docBytes, _ := json.MarshalIndent(record.Event.FullDocument, "", "  ") 
 fmt.Printf("Full document: %s\n", string(docBytes))
}
Tutorial
1302

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using Java.
import java.util.List;
import java.util.Map;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
public class Example implements RequestHandler<Map<String, Object>, String> { 
    @SuppressWarnings("unchecked") 
    @Override 
    public String handleRequest(Map<String, Object> event, Context context) { 
        List<Map<String, Object>> events = (List<Map<String, Object>>) 
 event.get("events"); 
        for (Map<String, Object> record : events) { 
            Map<String, Object> eventData = (Map<String, Object>) 
 record.get("event"); 
            processEventData(eventData); 
        } 
        return "OK"; 
    } 
    @SuppressWarnings("unchecked") 
    private void processEventData(Map<String, Object> eventData) { 
        String operationType = (String) eventData.get("operationType"); 
        System.out.println("operationType: %s".formatted(operationType)); 
        Map<String, Object> ns = (Map<String, Object>) eventData.get("ns"); 
Tutorial
1303

AWS Lambda
Developer Guide
        String db = (String) ns.get("db"); 
        System.out.println("db: %s".formatted(db)); 
        String coll = (String) ns.get("coll"); 
        System.out.println("coll: %s".formatted(coll)); 
        Map<String, Object> fullDocument = (Map<String, Object>) 
 eventData.get("fullDocument"); 
        System.out.println("fullDocument: %s".formatted(fullDocument)); 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using JavaScript.
console.log('Loading function');
exports.handler = async (event, context) => { 
    event.events.forEach(record => { 
        logDocumentDBEvent(record); 
    }); 
    return 'OK';
};
const logDocumentDBEvent = (record) => { 
    console.log('Operation type: ' + record.event.operationType); 
    console.log('db: ' + record.event.ns.db); 
    console.log('collection: ' + record.event.ns.coll); 
    console.log('Full document:', JSON.stringify(record.event.fullDocument, 
 null, 2));
};
Tutorial
1304

AWS Lambda
Developer Guide
Consuming a Amazon DocumentDB event with Lambda using TypeScript
import { DocumentDBEventRecord, DocumentDBEventSubscriptionContext } from 
 'aws-lambda';
console.log('Loading function');
export const handler = async ( 
  event: DocumentDBEventSubscriptionContext, 
  context: any
): Promise<string> => { 
  event.events.forEach((record: DocumentDBEventRecord) => { 
    logDocumentDBEvent(record); 
  }); 
  return 'OK';
};
const logDocumentDBEvent = (record: DocumentDBEventRecord): void => { 
  console.log('Operation type: ' + record.event.operationType); 
  console.log('db: ' + record.event.ns.db); 
  console.log('collection: ' + record.event.ns.coll); 
  console.log('Full document:', JSON.stringify(record.event.fullDocument, 
 null, 2));
};
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using PHP.
Tutorial
1305

AWS Lambda
Developer Guide
<?php
require __DIR__.'/vendor/autoload.php';
use Bref\Context\Context;
use Bref\Event\Handler;
class DocumentDBEventHandler implements Handler
{ 
    public function handle($event, Context $context): string 
    { 
        $events = $event['events'] ?? []; 
        foreach ($events as $record) { 
            $this->logDocumentDBEvent($record['event']); 
        } 
        return 'OK'; 
    } 
    private function logDocumentDBEvent($event): void 
    { 
        // Extract information from the event record 
        $operationType = $event['operationType'] ?? 'Unknown'; 
        $db = $event['ns']['db'] ?? 'Unknown'; 
        $collection = $event['ns']['coll'] ?? 'Unknown'; 
        $fullDocument = $event['fullDocument'] ?? []; 
        // Log the event details 
        echo "Operation type: $operationType\n"; 
        echo "Database: $db\n"; 
        echo "Collection: $collection\n"; 
        echo "Full document: " . json_encode($fullDocument, 
 JSON_PRETTY_PRINT) . "\n"; 
    }
}
return new DocumentDBEventHandler();
Tutorial
1306

AWS Lambda
Developer Guide
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using Python.
import json
def lambda_handler(event, context): 
    for record in event.get('events', []): 
        log_document_db_event(record) 
    return 'OK'
def log_document_db_event(record): 
    event_data = record.get('event', {}) 
    operation_type = event_data.get('operationType', 'Unknown') 
    db = event_data.get('ns', {}).get('db', 'Unknown') 
    collection = event_data.get('ns', {}).get('coll', 'Unknown') 
    full_document = event_data.get('fullDocument', {}) 
    print(f"Operation type: {operation_type}") 
    print(f"db: {db}") 
    print(f"collection: {collection}") 
    print("Full document:", json.dumps(full_document, indent=2))
Tutorial
1307

AWS Lambda
Developer Guide
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using Ruby.
require 'json'
def lambda_handler(event:, context:) 
  event['events'].each do |record| 
    log_document_db_event(record) 
  end 
  'OK'
end
def log_document_db_event(record) 
  event_data = record['event'] || {} 
  operation_type = event_data['operationType'] || 'Unknown' 
  db = event_data.dig('ns', 'db') || 'Unknown' 
  collection = event_data.dig('ns', 'coll') || 'Unknown' 
  full_document = event_data['fullDocument'] || {} 
  puts "Operation type: #{operation_type}" 
  puts "db: #{db}" 
  puts "collection: #{collection}" 
  puts "Full document: #{JSON.pretty_generate(full_document)}"
end
Tutorial
1308

AWS Lambda
Developer Guide
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming a Amazon DocumentDB event with Lambda using Rust.
use lambda_runtime::{service_fn, tracing, Error, LambdaEvent};
use aws_lambda_events::{ 
    event::documentdb::{DocumentDbEvent, DocumentDbInnerEvent}, 
   };
// Built with the following dependencies:
//lambda_runtime = "0.11.1"
//serde_json = "1.0"
//tokio = { version = "1", features = ["macros"] }
//tracing = { version = "0.1", features = ["log"] }
//tracing-subscriber = { version = "0.3", default-features = false, features 
 = ["fmt"] }
//aws_lambda_events = "0.15.0"
async fn function_handler(event: LambdaEvent<DocumentDbEvent>) ->Result<(), 
 Error> { 
     
    tracing::info!("Event Source ARN: {:?}", event.payload.event_source_arn); 
    tracing::info!("Event Source: {:?}", event.payload.event_source); 
   
    let records = &event.payload.events; 
    
    if records.is_empty() { 
        tracing::info!("No records found. Exiting."); 
        return Ok(()); 
    } 
Tutorial
1309

AWS Lambda
Developer Guide
    for record in records{ 
        log_document_db_event(record); 
    } 
    tracing::info!("Document db records processed"); 
    // Prepare the response 
    Ok(())
}
fn log_document_db_event(record: &DocumentDbInnerEvent)-> Result<(), Error>{ 
    tracing::info!("Change Event: {:?}", record.event); 
     
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
    .with_max_level(tracing::Level::INFO) 
    .with_target(false) 
    .without_time() 
    .init(); 
    let func = service_fn(function_handler); 
    lambda_runtime::run(func).await?; 
    Ok(()) 
     
}
2.
In the Code source pane on the Lambda console, paste the code into the code editor, replacing 
the code that Lambda created.
3.
In the DEPLOY section, choose Deploy to update your function's code:
Tutorial
1310

AWS Lambda
Developer Guide
Create the Lambda event source mapping
Create the event source mapping that associates your Amazon DocumentDB change stream with 
your Lambda function. After you create this event source mapping, AWS Lambda immediately 
starts polling the stream.
To create the event source mapping
1.
Open the Functions page in the Lambda console.
2.
Choose the ProcessDocumentDBRecords function you created earlier.
3.
Choose the Conﬁgurationtab, then choose Triggers in the left menu.
4.
Choose Add trigger.
5.
Under Trigger conﬁguration, for the source, select Amazon DocumentDB.
6.
Create the event source mapping with the following conﬁguration:
• Amazon DocumentDB cluster: Choose the cluster you created earlier.
• Database name: docdbdemo
• Collection name: products
• Batch size: 1
• Starting position: Latest
• Authentication: BASIC_AUTH
• Secrets Manager key: Choose the secret for your Amazon DocumentDB cluster. It will be 
called something like rds!cluster-12345678-a6f0-52c0-b290-db4aga89274f.
• Batch window: 1
• Full document conﬁguration: UpdateLookup
7.
Choose Add. Creating your event source mapping can take a few minutes.
Tutorial
1311

AWS Lambda
Developer Guide
Test your function
Wait for the event source mapping to reach the Enabled state. This can take several minutes. Then, 
test the end-to-end setup by inserting, updating, and deleting database records. Before you begin:
1.
Reconnect to your Amazon DocumentDB cluster in your CloudShell environment.
2.
Run the following command to ensure that you’re using the docdbdemo database:
use docdbdemo
Insert a record
Insert a record into the products collection of the docdbdemo database:
db.products.insertOne({"name":"Pencil", "price": 1.00})
Verify that your function successfully processed this event by checking CloudWatch Logs. You 
should see a log entry like this:
Tutorial
1312

AWS Lambda
Developer Guide
Update a record
Update the record you just inserted with the following command:
db.products.updateOne( 
    { "name": "Pencil" }, 
    { $set: { "price": 0.50 }}
)
Verify that your function successfully processed this event by checking CloudWatch Logs. You 
should see a log entry like this:
Delete a record
Delete the record that you just updated with the following command:
db.products.deleteOne( { "name": "Pencil" } )
Verify that your function successfully processed this event by checking CloudWatch Logs. You 
should see a log entry like this:
Tutorial
1313

AWS Lambda
Developer Guide
Troubleshooting
If you don't see any database events in your function's CloudWatch logs, check the following:
• Make sure that the Lambda event source mapping (also known as a trigger) is in the Enabled
state. Event source mappings can take several minutes to create.
• If the event source mapping is Enabled but you still don't see database events in CloudWatch:
• Make sure that the Database name in the event source mapping is set to docdbdemo.
• Check the event source mapping Last processing result ﬁeld for the following message 
"PROBLEM: Connection error. Your VPC must be able to connect to Lambda and STS, as well as 
Secrets Manager if authentication is required." If you see this error, make sure that you created 
the Lambda and Secrets Manager VPC interface endpoints, and that the endpoints use the 
same VPC and subnets that your Amazon DocumentDB cluster uses.
Tutorial
1314

AWS Lambda
Developer Guide
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
Tutorial
1315

AWS Lambda
Developer Guide
To delete the VPC endpoints
1.
Open the VPC console. In the left menu, under Virtual private cloud, choose Endpoints.
2.
Select the endpoints you created.
3.
Choose Actions, Delete VPC endpoints.
4.
Enter delete in the text input ﬁeld.
5.
Choose Delete.
To delete the Amazon DocumentDB cluster
1.
Open the Amazon DocumentDB console.
2.
Choose the Amazon DocumentDB cluster you created for this tutorial, and disable deletion 
protection.
3.
In the main Clusters page, choose your Amazon DocumentDB cluster again.
4.
Choose Actions, Delete.
5.
For Create ﬁnal cluster snapshot, select No.
6.
Enter delete in the text input ﬁeld.
7.
Choose Delete.
To delete the secret in Secrets Manager
1.
Open the Secrets Manager console.
2.
Choose the secret you created for this tutorial.
3.
Choose Actions, Delete secret.
4.
Choose Schedule deletion.
Tutorial
1316

AWS Lambda
Developer Guide
Using AWS Lambda with Amazon DynamoDB
Note
If you want to send data to a target other than a Lambda function or enrich the data before 
sending it, see  Amazon EventBridge Pipes.
You can use an AWS Lambda function to process records in an Amazon DynamoDB stream. With 
DynamoDB Streams, you can trigger a Lambda function to perform additional work each time a 
DynamoDB table is updated.
Topics
• Polling and batching streams
• Polling and stream starting positions
• Simultaneous readers of a shard in DynamoDB Streams
• Example event
• Process DynamoDB records with Lambda
• Conﬁguring partial batch response with DynamoDB and Lambda
• Retain discarded records for a DynamoDB event source in Lambda
• Implementing stateful DynamoDB stream processing in Lambda
• Lambda parameters for Amazon DynamoDB event source mappings
• Using event ﬁltering with a DynamoDB event source
• Tutorial: Using AWS Lambda with Amazon DynamoDB streams
Polling and batching streams
Lambda polls shards in your DynamoDB stream for records at a base rate of 4 times per second. 
When records are available, Lambda invokes your function and waits for the result. If processing 
succeeds, Lambda resumes polling until it receives more records.
By default, Lambda invokes your function as soon as records are available. If the batch that 
Lambda reads from the event source has only one record in it, Lambda sends only one record to 
the function. To avoid invoking the function with a small number of records, you can tell the event 
DynamoDB
1317

AWS Lambda
Developer Guide
source to buﬀer records for up to 5 minutes by conﬁguring a batching window. Before invoking the 
function, Lambda continues to read records from the event source until it has gathered a full batch, 
the batching window expires, or the batch reaches the payload limit of 6 MB. For more information, 
see Batching behavior.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
Lambda doesn't wait for any conﬁgured extensions to complete before sending the next batch 
for processing. In other words, your extensions may continue to run as Lambda processes the next 
batch of records. This can cause throttling issues if you breach any of your account's concurrency
settings or limits. To detect whether this is a potential issue, monitor your functions and check 
whether you're seeing higher concurrency metrics than expected for your event source mapping. 
Due to short times in between invokes, Lambda may brieﬂy report higher concurrency usage than 
the number of shards. This can be true even for Lambda functions without extensions.
Conﬁgure the  ParallelizationFactor setting to process one shard of a DynamoDB stream with more 
than one Lambda invocation simultaneously. You can specify the number of concurrent batches 
that Lambda polls from a shard via a parallelization factor from 1 (default) to 10. For example, 
when you set ParallelizationFactor to 2, you can have 200 concurrent Lambda invocations 
at maximum to process 100 DynamoDB stream shards (though in practice, you may see diﬀerent 
values for the ConcurrentExecutions metric). This helps scale up the processing throughput 
when the data volume is volatile and the IteratorAge is high. When you increase the number of 
concurrent batches per shard, Lambda still ensures in-order processing at the item (partition and 
sort key) level.
Polling and stream starting positions
Be aware that stream polling during event source mapping creation and updates is eventually 
consistent.
• During event source mapping creation, it may take several minutes to start polling events from 
the stream.
Polling and stream starting positions
1318

AWS Lambda
Developer Guide
• During event source mapping updates, it may take several minutes to stop and restart polling 
events from the stream.
This behavior means that if you specify LATEST as the starting position for the stream, the event 
source mapping could miss events during creation or updates. To ensure that no events are missed, 
specify the stream starting position as TRIM_HORIZON.
Simultaneous readers of a shard in DynamoDB Streams
For single-Region tables that are not global tables, you can design for up to two Lambda functions 
to read from the same DynamoDB Streams shard at the same time. Exceeding this limit can result 
in request throttling. For global tables, we recommend you limit the number of simultaneous 
functions to one to avoid request throttling.
Example event
Example
{ 
  "Records": [ 
    { 
      "eventID": "1", 
      "eventVersion": "1.0", 
      "dynamodb": { 
        "Keys": { 
          "Id": { 
            "N": "101" 
          } 
        }, 
        "NewImage": { 
          "Message": { 
            "S": "New item!" 
          }, 
          "Id": { 
            "N": "101" 
          } 
        }, 
        "StreamViewType": "NEW_AND_OLD_IMAGES", 
        "SequenceNumber": "111", 
        "SizeBytes": 26 
      }, 
Simultaneous readers
1319

AWS Lambda
Developer Guide
      "awsRegion": "us-west-2", 
      "eventName": "INSERT", 
      "eventSourceARN": "arn:aws:dynamodb:us-east-2:123456789012:table/my-table/
stream/2024-06-10T19:26:16.525", 
      "eventSource": "aws:dynamodb" 
    }, 
    { 
      "eventID": "2", 
      "eventVersion": "1.0", 
      "dynamodb": { 
        "OldImage": { 
          "Message": { 
            "S": "New item!" 
          }, 
          "Id": { 
            "N": "101" 
          } 
        }, 
        "SequenceNumber": "222", 
        "Keys": { 
          "Id": { 
            "N": "101" 
          } 
        }, 
        "SizeBytes": 59, 
        "NewImage": { 
          "Message": { 
            "S": "This item has changed" 
          }, 
          "Id": { 
            "N": "101" 
          } 
        }, 
        "StreamViewType": "NEW_AND_OLD_IMAGES" 
      }, 
      "awsRegion": "us-west-2", 
      "eventName": "MODIFY", 
      "eventSourceARN": "arn:aws:dynamodb:us-east-2:123456789012:table/my-table/
stream/2024-06-10T19:26:16.525", 
      "eventSource": "aws:dynamodb" 
    } 
  ]}
Example event
1320

AWS Lambda
Developer Guide
Process DynamoDB records with Lambda
Create an event source mapping to tell Lambda to send records from your stream to a Lambda 
function. You can create multiple event source mappings to process the same data with multiple 
Lambda functions, or to process items from multiple streams with a single function.
To conﬁgure your function to read from DynamoDB Streams, attach the
AWSLambdaDynamoDBExecutionRole AWS managed policy to your execution role and then create 
a DynamoDB trigger.
To add permissions and create a trigger
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Choose the Conﬁguration tab, and then choose Permissions.
4.
Under Role name, choose the link to your execution role. This link opens the role in the IAM 
console.
5.
Choose Add permissions, and then choose Attach policies.
6.
In the search ﬁeld, enter AWSLambdaDynamoDBExecutionRole. Add this policy to your 
execution role. This is an AWS managed policy that contains the permissions your function 
needs to read from the DynamoDB stream. For more information about this policy, see
AWSLambdaDynamoDBExecutionRole in the AWS Managed Policy Reference.
7.
Go back to your function in the Lambda console. Under Function overview, choose Add 
trigger.
Create mapping
1321

AWS Lambda
Developer Guide
8.
Choose a trigger type.
9.
Conﬁgure the required options, and then choose Add.
Lambda supports the following options for DynamoDB event sources:
Event source options
• DynamoDB table – The DynamoDB table to read records from.
• Batch size – The number of records to send to the function in each batch, up to 10,000. Lambda 
passes all of the records in the batch to the function in a single call, as long as the total size of 
the events doesn't exceed the payload limit for synchronous invocation (6 MB).
• Batch window – Specify the maximum amount of time to gather records before invoking the 
function, in seconds.
• Starting position – Process only new records, or all existing records.
• Latest – Process new records that are added to the stream.
• Trim horizon – Process all records in the stream.
After processing any existing records, the function is caught up and continues to process new 
records.
• On-failure destination – A standard SQS queue or standard SNS topic for records that can't be 
processed. When Lambda discards a batch of records that's too old or has exhausted all retries, 
Lambda sends details about the batch to the queue or topic.
• Retry attempts – The maximum number of times that Lambda retries when the function returns 
an error. This doesn't apply to service errors or throttles where the batch didn't reach the 
function.
• Maximum age of record – The maximum age of a record that Lambda sends to your function.
• Split batch on error – When the function returns an error, split the batch into two before 
retrying. Your original batch size setting remains unchanged.
Create mapping
1322

AWS Lambda
Developer Guide
• Concurrent batches per shard – Concurrently process multiple batches from the same shard.
• Enabled – Set to true to enable the event source mapping. Set to false to stop processing 
records. Lambda keeps track of the last record processed and resumes processing from that point 
when the mapping is reenabled.
Note
You are not charged for GetRecords API calls invoked by Lambda as part of DynamoDB 
triggers.
To manage the event source conﬁguration later, choose the trigger in the designer.
Conﬁguring partial batch response with DynamoDB and Lambda
When consuming and processing streaming data from an event source, by default Lambda 
checkpoints to the highest sequence number of a batch only when the batch is a complete 
success. Lambda treats all other results as a complete failure and retries processing the batch up 
to the retry limit. To allow for partial successes while processing batches from a stream, turn on
ReportBatchItemFailures. Allowing partial successes can help to reduce the number of retries 
on a record, though it doesn’t entirely prevent the possibility of retries in a successful record.
To turn on ReportBatchItemFailures, include the enum value ReportBatchItemFailures
in the FunctionResponseTypes list. This list indicates which response types are enabled for your 
function. You can conﬁgure this list when you create or update an event source mapping.
Report syntax
When conﬁguring reporting on batch item failures, the StreamsEventResponse class is returned 
with a list of batch item failures. You can use a StreamsEventResponse object to return the 
sequence number of the ﬁrst failed record in the batch. You can also create your own custom class 
using the correct response syntax. The following JSON structure shows the required response 
syntax:
{  
  "batchItemFailures": [  
        { 
            "itemIdentifier": "<SequenceNumber>" 
Batch item failures
1323

AWS Lambda
Developer Guide
        } 
    ]
}
Note
If the batchItemFailures array contains multiple items, Lambda uses the record with 
the lowest sequence number as the checkpoint. Lambda then retries all records starting 
from that checkpoint.
Success and failure conditions
Lambda treats a batch as a complete success if you return any of the following:
• An empty batchItemFailure list
• A null batchItemFailure list
• An empty EventResponse
• A null EventResponse
Lambda treats a batch as a complete failure if you return any of the following:
• An empty string itemIdentifier
• A null itemIdentifier
• An itemIdentifier with a bad key name
Lambda retries failures based on your retry strategy.
Bisecting a batch
If your invocation fails and BisectBatchOnFunctionError is turned on, the batch is bisected 
regardless of your ReportBatchItemFailures setting.
When a partial batch success response is received and both BisectBatchOnFunctionError
and ReportBatchItemFailures are turned on, the batch is bisected at the returned sequence 
number and Lambda retries only the remaining records.
Here are some examples of function code that return the list of failed message IDs in the batch:
Batch item failures
1324

AWS Lambda
Developer Guide
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
using System.Text.Json;
using System.Text;
using Amazon.Lambda.Core;
using Amazon.Lambda.DynamoDBEvents;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace AWSLambda_DDB;
public class Function
{ 
    public StreamsEventResponse FunctionHandler(DynamoDBEvent dynamoEvent, 
 ILambdaContext context) 
    { 
        context.Logger.LogInformation($"Beginning to process 
 {dynamoEvent.Records.Count} records..."); 
        List<StreamsEventResponse.BatchItemFailure> batchItemFailures = new 
 List<StreamsEventResponse.BatchItemFailure>(); 
        StreamsEventResponse streamsEventResponse = new StreamsEventResponse(); 
        foreach (var record in dynamoEvent.Records) 
        { 
            try 
            { 
                var sequenceNumber = record.Dynamodb.SequenceNumber; 
Batch item failures
1325

AWS Lambda
Developer Guide
                context.Logger.LogInformation(sequenceNumber); 
            } 
            catch (Exception ex) 
            { 
                context.Logger.LogError(ex.Message); 
                batchItemFailures.Add(new StreamsEventResponse.BatchItemFailure() 
 { ItemIdentifier = record.Dynamodb.SequenceNumber }); 
            } 
        } 
        if (batchItemFailures.Count > 0) 
        { 
            streamsEventResponse.BatchItemFailures = batchItemFailures; 
        } 
        context.Logger.LogInformation("Stream processing complete."); 
        return streamsEventResponse; 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
Batch item failures
1326

AWS Lambda
Developer Guide
type BatchItemFailure struct { 
 ItemIdentifier string `json:"ItemIdentifier"`
}
type BatchResult struct { 
 BatchItemFailures []BatchItemFailure `json:"BatchItemFailures"`
}
func HandleRequest(ctx context.Context, event events.DynamoDBEvent) 
 (*BatchResult, error) { 
 var batchItemFailures []BatchItemFailure 
 curRecordSequenceNumber := "" 
 for _, record := range event.Records { 
  // Process your record 
  curRecordSequenceNumber = record.Change.SequenceNumber 
 } 
 if curRecordSequenceNumber != "" { 
  batchItemFailures = append(batchItemFailures, BatchItemFailure{ItemIdentifier: 
 curRecordSequenceNumber}) 
 } 
  
 batchResult := BatchResult{ 
  BatchItemFailures: batchItemFailures, 
 } 
 return &batchResult, nil
}
func main() { 
 lambda.Start(HandleRequest)
}
Batch item failures
1327

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.DynamodbEvent;
import com.amazonaws.services.lambda.runtime.events.StreamsEventResponse;
import com.amazonaws.services.lambda.runtime.events.models.dynamodb.StreamRecord;
import java.util.ArrayList;
import java.util.List;
public class ProcessDynamodbRecords implements RequestHandler<DynamodbEvent, 
 StreamsEventResponse> { 
    @Override 
    public StreamsEventResponse handleRequest(DynamodbEvent input, Context 
 context) { 
        List<StreamsEventResponse.BatchItemFailure> batchItemFailures = new 
 ArrayList<>(); 
        String curRecordSequenceNumber = ""; 
        for (DynamodbEvent.DynamodbStreamRecord dynamodbStreamRecord : 
 input.getRecords()) { 
          try { 
                //Process your record 
                StreamRecord dynamodbRecord = dynamodbStreamRecord.getDynamodb(); 
                curRecordSequenceNumber = dynamodbRecord.getSequenceNumber(); 
                 
            } catch (Exception e) { 
Batch item failures
1328

AWS Lambda
Developer Guide
                /* Since we are working with streams, we can return the failed 
 item immediately. 
                   Lambda will immediately begin to retry processing from this 
 failed item onwards. */ 
                batchItemFailures.add(new 
 StreamsEventResponse.BatchItemFailure(curRecordSequenceNumber)); 
                return new StreamsEventResponse(batchItemFailures); 
            } 
        } 
        
       return new StreamsEventResponse();    
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using JavaScript.
export const handler = async (event) => { 
  const records = event.Records; 
  let curRecordSequenceNumber = ""; 
  for (const record of records) { 
    try { 
      // Process your record 
      curRecordSequenceNumber = record.dynamodb.SequenceNumber; 
    } catch (e) { 
      // Return failed record's sequence number 
      return { batchItemFailures: [{ itemIdentifier: 
 curRecordSequenceNumber }] }; 
    } 
  } 
Batch item failures
1329

AWS Lambda
Developer Guide
  return { batchItemFailures: [] };
};
Reporting DynamoDB batch item failures with Lambda using TypeScript.
import { 
  DynamoDBBatchResponse, 
  DynamoDBBatchItemFailure, 
  DynamoDBStreamEvent,
} from "aws-lambda";
export const handler = async ( 
  event: DynamoDBStreamEvent
): Promise<DynamoDBBatchResponse> => { 
  const batchItemFailures: DynamoDBBatchItemFailure[] = []; 
  let curRecordSequenceNumber; 
  for (const record of event.Records) { 
    curRecordSequenceNumber = record.dynamodb?.SequenceNumber; 
    if (curRecordSequenceNumber) { 
      batchItemFailures.push({ 
        itemIdentifier: curRecordSequenceNumber, 
      }); 
    } 
  } 
  return { batchItemFailures: batchItemFailures };
};
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Batch item failures
1330

AWS Lambda
Developer Guide
Reporting DynamoDB batch item failures with Lambda using PHP.
<?php
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\DynamoDb\DynamoDbEvent;
use Bref\Event\Handler as StdHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler implements StdHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
    public function handle(mixed $event, Context $context): array 
    { 
        $dynamoDbEvent = new DynamoDbEvent($event); 
        $this->logger->info("Processing records"); 
        $records = $dynamoDbEvent->getRecords(); 
        $failedRecords = []; 
        foreach ($records as $record) { 
            try { 
                $data = $record->getData(); 
                $this->logger->info(json_encode($data)); 
                // TODO: Do interesting work based on the new data 
            } catch (Exception $e) { 
                $this->logger->error($e->getMessage()); 
                // failed processing the record 
                $failedRecords[] = $record->getSequenceNumber(); 
            } 
        } 
        $totalRecords = count($records); 
Batch item failures
1331

AWS Lambda
Developer Guide
        $this->logger->info("Successfully processed $totalRecords records"); 
        // change format for the response 
        $failures = array_map( 
            fn(string $sequenceNumber) => ['itemIdentifier' => $sequenceNumber], 
            $failedRecords 
        ); 
        return [ 
            'batchItemFailures' => $failures 
        ]; 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using Python.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def handler(event, context): 
    records = event.get("Records") 
    curRecordSequenceNumber = "" 
     
    for record in records: 
        try: 
            # Process your record 
            curRecordSequenceNumber = record["dynamodb"]["SequenceNumber"] 
        except Exception as e: 
            # Return failed record's sequence number 
Batch item failures
1332

AWS Lambda
Developer Guide
            return {"batchItemFailures":[{"itemIdentifier": 
 curRecordSequenceNumber}]} 
    return {"batchItemFailures":[]}
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using Ruby.
def lambda_handler(event:, context:) 
    records = event["Records"] 
    cur_record_sequence_number = "" 
   
    records.each do |record| 
      begin 
        # Process your record 
        cur_record_sequence_number = record["dynamodb"]["SequenceNumber"] 
      rescue StandardError => e 
        # Return failed record's sequence number 
        return {"batchItemFailures" => [{"itemIdentifier" => 
 cur_record_sequence_number}]} 
      end 
    end 
   
    {"batchItemFailures" => []} 
  end
Batch item failures
1333

AWS Lambda
Developer Guide
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting DynamoDB batch item failures with Lambda using Rust.
use aws_lambda_events::{ 
    event::dynamodb::{Event, EventRecord, StreamRecord}, 
    streams::{DynamoDbBatchItemFailure, DynamoDbEventResponse},
};
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
/// Process the stream record
fn process_record(record: &EventRecord) -> Result<(), Error> { 
    let stream_record: &StreamRecord = &record.change; 
    // process your stream record here... 
    tracing::info!("Data: {:?}", stream_record); 
    Ok(())
}
/// Main Lambda handler here...
async fn function_handler(event: LambdaEvent<Event>) -> 
 Result<DynamoDbEventResponse, Error> { 
    let mut response = DynamoDbEventResponse { 
        batch_item_failures: vec![], 
    }; 
    let records = &event.payload.records; 
    if records.is_empty() { 
        tracing::info!("No records found. Exiting."); 
        return Ok(response); 
    } 
    for record in records { 
Batch item failures
1334

AWS Lambda
Developer Guide
        tracing::info!("EventId: {}", record.event_id); 
        // Couldn't find a sequence number 
        if record.change.sequence_number.is_none() { 
            response.batch_item_failures.push(DynamoDbBatchItemFailure { 
                item_identifier: Some("".to_string()), 
            }); 
            return Ok(response); 
        } 
        // Process your record here... 
        if process_record(record).is_err() { 
            response.batch_item_failures.push(DynamoDbBatchItemFailure { 
                item_identifier: record.change.sequence_number.clone(), 
            }); 
            /* Since we are working with streams, we can return the failed item 
 immediately. 
            Lambda will immediately begin to retry processing from this failed 
 item onwards. */ 
            return Ok(response); 
        } 
    } 
    tracing::info!("Successfully processed {} record(s)", records.len()); 
    Ok(response)
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        // disable printing the name of the module in every log line. 
        .with_target(false) 
        // disabling time is handy because CloudWatch will add the ingestion 
 time. 
        .without_time() 
        .init(); 
    run(service_fn(function_handler)).await
}
Batch item failures
1335

AWS Lambda
Developer Guide
Retain discarded records for a DynamoDB event source in Lambda
Error handling for DynamoDB event source mappings depends on whether the error occurs before 
the function is invoked or during function invocation:
• Before invocation: If a Lambda event source mapping is unable to invoke the function due 
to throttling or other issues, it retries until the records expire or exceed the maximum age 
conﬁgured on the event source mapping (MaximumRecordAgeInSeconds).
• During invocation: If the function is invoked but returns an error, Lambda retries until the 
records expire, exceed the maximum age (MaximumRecordAgeInSeconds), or reach the 
conﬁgured retry quota (MaximumRetryAttempts). For function errors, you can also conﬁgure
BisectBatchOnFunctionError, which splits a failed batch into two smaller batches, isolating bad 
records and avoiding timeouts. Splitting batches doesn't consume the retry quota.
If the error handling measures fail, Lambda discards the records and continues processing batches 
from the stream. With the default settings, this means that a bad record can block processing on 
the aﬀected shard for up to one day. To avoid this, conﬁgure your function's event source mapping 
with a reasonable number of retries and a maximum record age that ﬁts your use case.
Conﬁguring destinations for failed invocations
To retain records of failed event source mapping invocations, add a destination to your function's 
event source mapping. Each record sent to the destination is a JSON document containing 
metadata about the failed invocation. For Amazon S3 destinations, Lambda also sends the entire 
invocation record along with the metadata. You can conﬁgure any Amazon SNS topic, Amazon SQS 
queue, or S3 bucket as a destination.
With Amazon S3 destinations, you can use the Amazon S3 Event Notiﬁcations feature to receive 
notiﬁcations when objects are uploaded to your destination S3 bucket. You can also conﬁgure S3 
Event Notiﬁcations to invoke another Lambda function to perform automated processing on failed 
batches.
Your execution role must have permissions for the destination:
• For SQS destinations: sqs:SendMessage
• For SNS destinations: sns:Publish
• For S3 bucket destinations:  s3:PutObject and s3:ListBucket
Error handling
1336

AWS Lambda
Developer Guide
If you've enabled encryption with your own KMS key for an S3 destination, your function's 
execution role must also have permission to call kms:GenerateDataKey. If the KMS key and S3 
bucket destination are in a diﬀerent account from your Lambda function and execution role, 
conﬁgure the KMS key to trust the execution role to allow kms:GenerateDataKey.
To conﬁgure an on-failure destination using the console, follow these steps:
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Under Function overview, choose Add destination.
4.
For Source, choose Event source mapping invocation.
5.
For Event source mapping, choose an event source that's conﬁgured for this function.
6.
For Condition, select On failure. For event source mapping invocations, this is the only 
accepted condition.
7.
For Destination type, choose the destination type that Lambda sends invocation records to.
8.
For Destination, choose a resource.
9.
Choose Save.
You can also conﬁgure an on-failure destination using the AWS Command Line Interface (AWS CLI). 
For example, the following create-event-source-mapping command adds an event source mapping 
with an SQS on-failure destination to MyFunction:
aws lambda create-event-source-mapping \
--function-name "MyFunction" \
--event-source-arn arn:aws:dynamodb:us-east-2:123456789012:table/my-table/
stream/2024-06-10T19:26:16.525 \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sqs:us-
east-1:123456789012:dest-queue"}}'
The following update-event-source-mapping command updates an event source mapping to send 
failed invocation records to an SNS destination after two retry attempts, or if the records are more 
than an hour old.
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--maximum-retry-attempts 2 \
Error handling
1337

AWS Lambda
Developer Guide
--maximum-record-age-in-seconds 3600 \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sns:us-
east-1:123456789012:dest-topic"}}'
Updated settings are applied asynchronously and aren't reﬂected in the output until the process 
completes. Use the get-event-source-mapping command to view the current status.
To remove a destination, supply an empty string as the argument to the destination-config
parameter:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--destination-config '{"OnFailure": {"Destination": ""}}'
Security best practices for Amazon S3 destinations
Deleting an S3 bucket that's conﬁgured as a destination without removing the destination from 
your function's conﬁguration can create a security risk. If another user knows your destination 
bucket's name, they can recreate the bucket in their AWS account. Records of failed invocations will 
be sent to their bucket, potentially exposing data from your function.
Warning
To ensure that invocation records from your function can't be sent to an S3 bucket 
in another AWS account, add a condition to your function's execution role that limits
s3:PutObject permissions to buckets in your account.
The following example shows an IAM policy that limits your function's s3:PutObject permissions 
to buckets in your account. This policy also gives Lambda the s3:ListBucket permission it needs 
to use an S3 bucket as a destination.
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Sid": "S3BucketResourceAccountWrite", 
            "Effect": "Allow", 
            "Action": [ 
Error handling
1338

AWS Lambda
Developer Guide
                "s3:PutObject", 
                "s3:ListBucket" 
            ], 
            "Resource": [ 
                "arn:aws:s3:::*/*", 
                "arn:aws:s3:::*" 
            ], 
            "Condition": { 
                "StringEquals": { 
                    "s3:ResourceAccount": "111122223333"
                } 
            } 
        } 
    ]
}
To add a permissions policy to your funcion's execution role using the AWS Management Console 
or AWS CLI, refer to the instructions in the following procedures:
Console
To add a permissions policy to a function's execution role (console)
1.
Open the Functions page of the Lambda console.
2.
Select the Lambda function whose execution role you want to modify.
3.
In the Conﬁguration tab, select Permissions.
4.
In the Execution role tab, select your function's Role name to open the role's IAM console 
page.
5.
Add a permissions policy to the role by doing the following:
a.
In the Permissions policies pane, choose Add permissions and select Create inline 
policy.
b.
In Policy editor, select JSON.
c.
Paste the policy you want to add into the editor (replacing the existing JSON), and 
then choose Next.
d.
Under Policy details, enter a Policy name.
e.
Choose Create policy.
Error handling
1339

AWS Lambda
Developer Guide
AWS CLI
To add a permissions policy to a function's execution role (CLI)
1.
Create a JSON policy document with the required permissions and save it in a local 
directory.
2.
Use the IAM put-role-policy CLI command to add the permissions to your function's 
execution role. Run the following command from the directory you saved your JSON policy 
document in and replace the role name, policy name, and policy document with your own 
values.
aws iam put-role-policy \
--role-name my_lambda_role \
--policy-name LambdaS3DestinationPolicy \
--policy-document file://my_policy.json
Example Amazon SNS and Amazon SQS invocation record
The following example shows an invocation record Lambda sends to an SQS or SNS destination for 
a DynamoDB stream.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-2:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:13:49.717Z", 
    "DDBStreamBatchInfo": { 
        "shardId": "shardId-00000001573689847184-864758bb", 
        "startSequenceNumber": "800000000003126276362", 
        "endSequenceNumber": "800000000003126276362", 
        "approximateArrivalOfFirstRecord": "2019-11-14T00:13:19Z", 
        "approximateArrivalOfLastRecord": "2019-11-14T00:13:19Z", 
Error handling
1340

AWS Lambda
Developer Guide
        "batchSize": 1, 
        "streamArn": "arn:aws:dynamodb:us-east-2:123456789012:table/mytable/
stream/2019-11-14T00:04:06.388" 
    }
}
You can use this information to retrieve the aﬀected records from the stream for troubleshooting. 
The actual records aren't included, so you must process this record and retrieve them from the 
stream before they expire and are lost.
Example Amazon S3 invocation record
The following example shows an invocation record Lambda sends to an S3 bucket for a DynamoDB 
stream. In addition to all of the ﬁelds from the previous example for SQS and SNS destinations, the
payload ﬁeld contains the original invocation record as an escaped JSON string.
{ 
    "requestContext": { 
        "requestId": "316aa6d0-8154-xmpl-9af7-85d5f4a6bc81", 
        "functionArn": "arn:aws:lambda:us-east-2:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:13:49.717Z", 
    "DDBStreamBatchInfo": { 
        "shardId": "shardId-00000001573689847184-864758bb", 
        "startSequenceNumber": "800000000003126276362", 
        "endSequenceNumber": "800000000003126276362", 
        "approximateArrivalOfFirstRecord": "2019-11-14T00:13:19Z", 
        "approximateArrivalOfLastRecord": "2019-11-14T00:13:19Z", 
        "batchSize": 1, 
        "streamArn": "arn:aws:dynamodb:us-east-2:123456789012:table/mytable/
stream/2019-11-14T00:04:06.388" 
    }, 
    "payload": "<Whole Event>" // Only available in S3
}
Error handling
1341

AWS Lambda
Developer Guide
The S3 object containing the invocation record uses the following naming convention:
aws/lambda/<ESM-UUID>/<shardID>/YYYY/MM/DD/YYYY-MM-DDTHH.MM.SS-<Random UUID>
Implementing stateful DynamoDB stream processing in Lambda
Lambda functions can run continuous stream processing applications. A stream represents 
unbounded data that ﬂows continuously through your application. To analyze information from 
this continuously updating input, you can bound the included records using a window deﬁned in 
terms of time.
Tumbling windows are distinct time windows that open and close at regular intervals. By default, 
Lambda invocations are stateless—you cannot use them for processing data across multiple 
continuous invocations without an external database. However, with tumbling windows, you can 
maintain your state across invocations. This state contains the aggregate result of the messages 
previously processed for the current window. Your state can be a maximum of 1 MB per shard. If it 
exceeds that size, Lambda terminates the window early.
Each record in a stream belongs to a speciﬁc window. Lambda will process each record at least 
once, but doesn't guarantee that each record will be processed only once. In rare cases, such as 
error handling, some records might be processed more than once. Records are always processed in 
order the ﬁrst time. If records are processed more than once, they might be processed out of order.
Aggregation and processing
Your user managed function is invoked both for aggregation and for processing the ﬁnal results 
of that aggregation. Lambda aggregates all records received in the window. You can receive these 
records in multiple batches, each as a separate invocation. Each invocation receives a state. Thus, 
when using tumbling windows, your Lambda function response must contain a state property. 
If the response does not contain a state property, Lambda considers this a failed invocation. To 
satisfy this condition, your function can return a TimeWindowEventResponse object, which has 
the following JSON shape:
Example TimeWindowEventResponse values
{ 
    "state": { 
        "1": 282, 
        "2": 715 
    }, 
Stateful processing
1342

AWS Lambda
Developer Guide
    "batchItemFailures": []
}
Note
For Java functions, we recommend using a Map<String, String> to represent the state.
At the end of the window, the ﬂag isFinalInvokeForWindow is set to true to indicate that this 
is the ﬁnal state and that it’s ready for processing. After processing, the window completes and 
your ﬁnal invocation completes, and then the state is dropped.
At the end of your window, Lambda uses ﬁnal processing for actions on the aggregation results. 
Your ﬁnal processing is synchronously invoked. After successful invocation, your function 
checkpoints the sequence number and stream processing continues. If invocation is unsuccessful, 
your Lambda function suspends further processing until a successful invocation.
Example DynamodbTimeWindowEvent
{ 
   "Records":[ 
      { 
         "eventID":"1", 
         "eventName":"INSERT", 
         "eventVersion":"1.0", 
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "NewImage":{ 
               "Message":{ 
                  "S":"New item!" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
Stateful processing
1343

AWS Lambda
Developer Guide
            "SequenceNumber":"111", 
            "SizeBytes":26, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
         }, 
         "eventSourceARN":"stream-ARN" 
      }, 
      { 
         "eventID":"2", 
         "eventName":"MODIFY", 
         "eventVersion":"1.0", 
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "NewImage":{ 
               "Message":{ 
                  "S":"This item has changed" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "OldImage":{ 
               "Message":{ 
                  "S":"New item!" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "SequenceNumber":"222", 
            "SizeBytes":59, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
         }, 
         "eventSourceARN":"stream-ARN" 
      }, 
      { 
         "eventID":"3", 
         "eventName":"REMOVE", 
         "eventVersion":"1.0", 
Stateful processing
1344

AWS Lambda
Developer Guide
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "OldImage":{ 
               "Message":{ 
                  "S":"This item has changed" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "SequenceNumber":"333", 
            "SizeBytes":38, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
         }, 
         "eventSourceARN":"stream-ARN" 
      } 
   ], 
    "window": { 
        "start": "2020-07-30T17:00:00Z", 
        "end": "2020-07-30T17:05:00Z" 
    }, 
    "state": { 
        "1": "state1" 
    }, 
    "shardId": "shard123456789", 
    "eventSourceARN": "stream-ARN", 
    "isFinalInvokeForWindow": false, 
    "isWindowTerminatedEarly": false
}
Conﬁguration
You can conﬁgure tumbling windows when you create or update an event source mapping. To 
conﬁgure a tumbling window, specify the window in seconds (TumblingWindowInSeconds). The 
following example AWS Command Line Interface (AWS CLI) command creates a streaming event 
source mapping that has a tumbling window of 120 seconds. The Lambda function deﬁned for 
aggregation and processing is named tumbling-window-example-function.
Stateful processing
1345

AWS Lambda
Developer Guide
aws lambda create-event-source-mapping \
--event-source-arn arn:aws:dynamodb:us-east-2:123456789012:table/my-table/
stream/2024-06-10T19:26:16.525 \
--function-name tumbling-window-example-function \
--starting-position TRIM_HORIZON \
--tumbling-window-in-seconds 120
Lambda determines tumbling window boundaries based on the time when records were inserted 
into the stream. All records have an approximate timestamp available that Lambda uses in 
boundary determinations.
Tumbling window aggregations do not support resharding. When the shard ends, Lambda 
considers the window closed, and the child shards start their own window in a fresh state.
Tumbling windows fully support the existing retry policies maxRetryAttempts and
maxRecordAge.
Example Handler.py – Aggregation and processing
The following Python function demonstrates how to aggregate and then process your ﬁnal state:
def lambda_handler(event, context): 
    print('Incoming event: ', event) 
    print('Incoming state: ', event['state'])
#Check if this is the end of the window to either aggregate or process. 
    if event['isFinalInvokeForWindow']: 
        # logic to handle final state of the window 
        print('Destination invoke') 
    else: 
        print('Aggregate invoke')
#Check for early terminations 
    if event['isWindowTerminatedEarly']: 
        print('Window terminated early') 
    #Aggregation logic 
    state = event['state'] 
    for record in event['Records']: 
        state[record['dynamodb']['NewImage']['Id']] = state.get(record['dynamodb']
['NewImage']['Id'], 0) + 1 
    print('Returning state: ', state) 
Stateful processing
1346

AWS Lambda
Developer Guide
    return {'state': state}
Lambda parameters for Amazon DynamoDB event source mappings
All Lambda event source types share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
DynamoDB Streams.
Parameter
Required
Default
Notes
BatchSize
N
100
Maximum: 10,000
BisectBatchOnFunct 
ionError
N
false
none
DestinationConﬁg
N
N/A
Standard Amazon 
SQS queue or 
standard Amazon 
SNS topic destination 
for discarded records
Enabled
N
true
none
EventSourceArn
Y
N/A
ARN of the data 
stream or a stream 
consumer
FilterCriteria
N
N/A
Control which events 
Lambda sends to 
your function
FunctionName
Y
N/A
none
FunctionResponseTy 
pes
N
N/A
To let your function 
report speciﬁc 
failures in a batch, 
include the value
ReportBat 
chItemFailures
Parameters
1347

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
in FunctionR 
esponseTypes
. 
For more informati 
on, see Conﬁguri 
ng partial batch 
response with 
DynamoDB and 
Lambda.
MaximumBa 
tchingWindowInSeco 
nds
N
0
none
MaximumRe 
cordAgeInSeconds
N
-1
-1 means inﬁnite: 
failed records are 
retried until the 
record expires. The
data retention limit 
for DynamoDB 
Streams is 24 hours.
Minimum: -1
Maximum: 604,800
MaximumRe 
tryAttempts
N
-1
-1 means inﬁnite: 
failed records are 
retried until the 
record expires
Minimum: 0
Maximum: 10,000
ParallelizationFactor
N
1
Maximum: 10
Parameters
1348

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
StartingPosition
Y
N/A
TRIM_HORIZON or 
LATEST
TumblingWindowInSe 
conds
N
N/A
Minimum: 0
Maximum: 900
Using event ﬁltering with a DynamoDB event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for DynamoDB event sources.
Note
DynamoDB event source mappings only support ﬁltering on the dynamodb key.
Topics
• DynamoDB event
• Filtering with table attributes
• Filtering with Boolean expressions
• Using the Exists operator
• JSON format for DynamoDB ﬁltering
DynamoDB event
Suppose you have a DynamoDB table with the primary key CustomerName and attributes
AccountManager and PaymentTerms. The following shows an example record from your 
DynamoDB table’s stream.
{ 
      "eventID": "1", 
Event ﬁltering
1349

AWS Lambda
Developer Guide
      "eventVersion": "1.0", 
      "dynamodb": { 
          "ApproximateCreationDateTime": "1678831218.0", 
          "Keys": { 
              "CustomerName": { 
                  "S": "AnyCompany Industries" 
              } 
          }, 
          "NewImage": { 
              "AccountManager": { 
                  "S": "Pat Candella" 
              }, 
              "PaymentTerms": { 
                  "S": "60 days" 
              }, 
              "CustomerName": { 
                  "S": "AnyCompany Industries" 
              } 
          }, 
          "SequenceNumber": "111", 
          "SizeBytes": 26, 
          "StreamViewType": "NEW_IMAGE" 
      } 
  }
To ﬁlter based on the key and attribute values in your DynamoDB table, use the dynamodb key in 
the record. The following sections provide examples for diﬀerent ﬁlter types.
Filtering with table keys
Suppose you want your function to process only those records where the primary key
CustomerName is “AnyCompany Industries.” The FilterCriteria object would be as follows.
{ 
     "Filters": [ 
          { 
              "Pattern": "{ \"dynamodb\" : { \"Keys\" : { \"CustomerName\" : { \"S\" : 
 [ \"AnyCompany Industries\" ] } } } }" 
          } 
      ] 
 }
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
Event ﬁltering
1350

AWS Lambda
Developer Guide
{ 
     "dynamodb": { 
          "Keys": { 
              "CustomerName": { 
                  "S": [ "AnyCompany Industries" ] 
                  } 
              } 
          } 
 }
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "dynamodb" : { "Keys" : { "CustomerName" : { "S" : [ "AnyCompany 
 Industries" ] } } } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:dynamodb:us-east-2:123456789012:table/my-table \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"Keys\" : 
 { \"CustomerName\" : { \"S\" : [ \"AnyCompany Industries\" ] } } } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"Keys\" : 
 { \"CustomerName\" : { \"S\" : [ \"AnyCompany Industries\" ] } } } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
Event ﬁltering
1351

AWS Lambda
Developer Guide
FilterCriteria: 
   Filters: 
     - Pattern: '{ "dynamodb" : { "Keys" : { "CustomerName" : { "S" : [ "AnyCompany 
 Industries" ] } } } }'
Filtering with table attributes
With DynamoDB, you can also use the NewImage and OldImage keys to ﬁlter for attribute values. 
Suppose you want to ﬁlter records where the AccountManager attribute in the latest table image 
is “Pat Candella” or "Shirley Rodriguez." The FilterCriteria object would be as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"dynamodb\" : { \"NewImage\" : { \"AccountManager\" : { \"S
\" : [ \"Pat Candella\", \"Shirley Rodriguez\" ] } } } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "dynamodb": { 
        "NewImage": { 
            "AccountManager": { 
                "S": [ "Pat Candella", "Shirley Rodriguez" ] 
            } 
        } 
    }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
Event ﬁltering
1352

AWS Lambda
Developer Guide
{ "dynamodb" : { "NewImage" : { "AccountManager" : { "S" : [ "Pat Candella", 
 "Shirley Rodriguez" ] } } } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:dynamodb:us-east-2:123456789012:table/my-table \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"NewImage
\" : { \"AccountManager\" : { \"S\" : [ \"Pat Candella\", \"Shirley Rodriguez
\" ] } } } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"NewImage
\" : { \"AccountManager\" : { \"S\" : [ \"Pat Candella\", \"Shirley Rodriguez
\" ] } } } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "dynamodb" : { "NewImage" : { "AccountManager" : { "S" : [ "Pat 
 Candella", "Shirley Rodriguez" ] } } } }'
Filtering with Boolean expressions
You can also create ﬁlters using Boolean AND expressions. These expressions can include both 
your table's key and attribute parameters. Suppose you want to ﬁlter records where the NewImage
value of AccountManager is "Pat Candella" and the OldImage value is "Terry Whitlock". The
FilterCriteria object would be as follows.
Event ﬁltering
1353

AWS Lambda
Developer Guide
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"dynamodb\" : { \"NewImage\" : { \"AccountManager\" : { \"S
\" : [ \"Pat Candella\" ] } } } , \"dynamodb\" : { \"OldImage\" : { \"AccountManager
\" : { \"S\" : [ \"Terry Whitlock\" ] } } } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{  
    "dynamodb" : {  
        "NewImage" : {  
            "AccountManager" : {  
                "S" : [  
                    "Pat Candella"  
                ]  
            }  
        }  
    },  
    "dynamodb": {  
        "OldImage": {  
            "AccountManager": {  
                "S": [  
                    "Terry Whitlock"  
                ]  
            }  
        }  
    }  
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
Event ﬁltering
1354

AWS Lambda
Developer Guide
{ "dynamodb" : { "NewImage" : { "AccountManager" : { "S" : [ "Pat 
 Candella" ] } } } , "dynamodb" : { "OldImage" : { "AccountManager" : { "S" : 
 [ "Terry Whitlock" ] } } } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:dynamodb:us-east-2:123456789012:table/my-table \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"NewImage
\" : { \"AccountManager\" : { \"S\" : [ \"Pat Candella\" ] } } } , \"dynamodb\" : 
 { \"OldImage\" : { \"AccountManager\" : { \"S\" : [ \"Terry Whitlock\" ] } } } } 
 "}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"dynamodb\" : { \"NewImage
\" : { \"AccountManager\" : { \"S\" : [ \"Pat Candella\" ] } } } , \"dynamodb\" : 
 { \"OldImage\" : { \"AccountManager\" : { \"S\" : [ \"Terry Whitlock\" ] } } } } 
 "}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "dynamodb" : { "NewImage" : { "AccountManager" : { "S" : [ "Pat 
 Candella" ] } } } , "dynamodb" : { "OldImage" : { "AccountManager" : { "S" : 
 [ "Terry Whitlock" ] } } } }'
Event ﬁltering
1355

AWS Lambda
Developer Guide
Note
DynamoDB event ﬁltering doesn’t support the use of numeric operators (numeric equals 
and numeric range). Even if items in your table are stored as numbers, these parameters are 
converted to strings in the JSON record object.
Using the Exists operator
Because of the way that JSON event objects from DynamoDB are structured, using the Exists 
operator requires special care. The Exists operator only works on leaf nodes in the event JSON, 
so if your ﬁlter pattern uses Exists to test for an intermediate node, it won't work. Consider the 
following DynamoDB table item:
{ 
  "UserID": {"S": "12345"}, 
  "Name": {"S": "John Doe"}, 
  "Organizations": {"L": [ 
      {"S":"Sales"}, 
      {"S":"Marketing"}, 
      {"S":"Support"} 
    ] 
  }
}
You might want to create a ﬁlter pattern like the following that would test for events containing
"Organizations":
{ "dynamodb" : { "NewImage" : { "Organizations" : [ { "exists": true } ] } } }
However, this ﬁlter pattern would never return a match because "Organizations" is not a leaf 
node. The following example shows how to properly use the Exists operator to construct the 
desired ﬁlter pattern:
{ "dynamodb" : { "NewImage" : {"Organizations": {"L": {"S": [ {"exists": 
 true } ] } } } } }
Event ﬁltering
1356

AWS Lambda
Developer Guide
JSON format for DynamoDB ﬁltering
To properly ﬁlter events from DynamoDB sources, both the data ﬁeld and your ﬁlter criteria for 
the data ﬁeld (dynamodb) must be in valid JSON format. If either ﬁeld isn't in a valid JSON format, 
Lambda drops the message or throws an exception. The following table summarizes the speciﬁc 
behavior:
Incoming data format
Filter pattern format for 
data properties
Resulting action
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Non-JSON
Lambda throws an exception 
at the time of the event 
source mapping creation or 
update. The ﬁlter pattern for 
data properties must be in a 
valid JSON format.
Non-JSON
Valid JSON
Lambda drops the record.
Non-JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Non-JSON
Non-JSON
Lambda throws an exception 
at the time of the event 
source mapping creation or 
update. The ﬁlter pattern for 
data properties must be in a 
valid JSON format.
Event ﬁltering
1357

AWS Lambda
Developer Guide
Tutorial: Using AWS Lambda with Amazon DynamoDB streams
In this tutorial, you create a Lambda function to consume events from an Amazon DynamoDB 
stream.
Prerequisites
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Create the execution role
Create the execution role that gives your function permission to access AWS resources.
To create an execution role
1.
Open the roles page in the IAM console.
2.
Choose Create role.
3.
Create a role with the following properties.
• Trusted entity – Lambda.
• Permissions – AWSLambdaDynamoDBExecutionRole.
• Role name – lambda-dynamodb-role.
The AWSLambdaDynamoDBExecutionRole has the permissions that the function needs to read 
items from DynamoDB and write logs to CloudWatch Logs.
Tutorial
1358

AWS Lambda
Developer Guide
Create the function
Create a Lambda function that processes your DynamoDB events. The function code writes some of 
the incoming event data to CloudWatch Logs.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
using System.Text.Json;
using System.Text;
using Amazon.Lambda.Core;
using Amazon.Lambda.DynamoDBEvents;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace AWSLambda_DDB;
public class Function
{ 
    public void FunctionHandler(DynamoDBEvent dynamoEvent, ILambdaContext 
 context) 
    { 
        context.Logger.LogInformation($"Beginning to process 
 {dynamoEvent.Records.Count} records..."); 
        foreach (var record in dynamoEvent.Records) 
        { 
            context.Logger.LogInformation($"Event ID: {record.EventID}"); 
Tutorial
1359

AWS Lambda
Developer Guide
            context.Logger.LogInformation($"Event Name: {record.EventName}"); 
            context.Logger.LogInformation(JsonSerializer.Serialize(record)); 
        } 
        context.Logger.LogInformation("Stream processing complete."); 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "github.com/aws/aws-lambda-go/lambda" 
 "github.com/aws/aws-lambda-go/events" 
 "fmt"
)
func HandleRequest(ctx context.Context, event events.DynamoDBEvent) (*string, 
 error) { 
 if len(event.Records) == 0 { 
  return nil, fmt.Errorf("received empty event") 
 } 
 for _, record := range event.Records { 
   LogDynamoDBRecord(record) 
 } 
Tutorial
1360

AWS Lambda
Developer Guide
 message := fmt.Sprintf("Records processed: %d", len(event.Records)) 
 return &message, nil
}
func main() { 
 lambda.Start(HandleRequest)
}
func LogDynamoDBRecord(record events.DynamoDBEventRecord){ 
 fmt.Println(record.EventID) 
 fmt.Println(record.EventName) 
 fmt.Printf("%+v\n", record.Change)
}
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using Java.
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.DynamodbEvent;
import 
 com.amazonaws.services.lambda.runtime.events.DynamodbEvent.DynamodbStreamRecord;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
public class example implements RequestHandler<DynamodbEvent, Void> { 
    private static final Gson GSON = new 
 GsonBuilder().setPrettyPrinting().create(); 
    @Override 
    public Void handleRequest(DynamodbEvent event, Context context) { 
Tutorial
1361

AWS Lambda
Developer Guide
        System.out.println(GSON.toJson(event)); 
        event.getRecords().forEach(this::logDynamoDBRecord); 
        return null; 
    } 
    private void logDynamoDBRecord(DynamodbStreamRecord record) { 
        System.out.println(record.getEventID()); 
        System.out.println(record.getEventName()); 
        System.out.println("DynamoDB Record: " + 
 GSON.toJson(record.getDynamodb())); 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using JavaScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
exports.handler = async (event, context) => { 
    console.log(JSON.stringify(event, null, 2)); 
    event.Records.forEach(record => { 
        logDynamoDBRecord(record); 
    });
};
const logDynamoDBRecord = (record) => { 
    console.log(record.eventID); 
    console.log(record.eventName); 
    console.log(`DynamoDB Record: ${JSON.stringify(record.dynamodb)}`);
};
Tutorial
1362

AWS Lambda
Developer Guide
Consuming a DynamoDB event with Lambda using TypeScript.
export const handler = async (event, context) => { 
    console.log(JSON.stringify(event, null, 2)); 
    event.Records.forEach(record => { 
        logDynamoDBRecord(record); 
    });
}
const logDynamoDBRecord = (record) => { 
    console.log(record.eventID); 
    console.log(record.eventName); 
    console.log(`DynamoDB Record: ${JSON.stringify(record.dynamodb)}`);
};
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using PHP.
<?php
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\DynamoDb\DynamoDbEvent;
use Bref\Event\DynamoDb\DynamoDbHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler extends DynamoDbHandler
{ 
    private StderrLogger $logger; 
Tutorial
1363

AWS Lambda
Developer Guide
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
    public function handleDynamoDb(DynamoDbEvent $event, Context $context): void 
    { 
        $this->logger->info("Processing DynamoDb table items"); 
        $records = $event->getRecords(); 
        foreach ($records as $record) { 
            $eventName = $record->getEventName(); 
            $keys = $record->getKeys(); 
            $old = $record->getOldImage(); 
            $new = $record->getNewImage(); 
             
            $this->logger->info("Event Name:".$eventName."\n"); 
            $this->logger->info("Keys:". json_encode($keys)."\n"); 
            $this->logger->info("Old Image:". json_encode($old)."\n"); 
            $this->logger->info("New Image:". json_encode($new)); 
             
            // TODO: Do interesting work based on the new data 
            // Any exception thrown will be logged and the invocation will be 
 marked as failed 
        } 
        $totalRecords = count($records); 
        $this->logger->info("Successfully processed $totalRecords items"); 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Tutorial
1364

AWS Lambda
Developer Guide
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using Python.
import json
def lambda_handler(event, context): 
    print(json.dumps(event, indent=2)) 
    for record in event['Records']: 
        log_dynamodb_record(record)
def log_dynamodb_record(record): 
    print(record['eventID']) 
    print(record['eventName']) 
    print(f"DynamoDB Record: {json.dumps(record['dynamodb'])}")
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using Ruby.
Tutorial
1365

AWS Lambda
Developer Guide
def lambda_handler(event:, context:) 
    return 'received empty event' if event['Records'].empty? 
   
    event['Records'].each do |record| 
      log_dynamodb_record(record) 
    end 
   
    "Records processed: #{event['Records'].length}" 
  end 
   
  def log_dynamodb_record(record) 
    puts record['eventID'] 
    puts record['eventName'] 
    puts "DynamoDB Record: #{JSON.generate(record['dynamodb'])}" 
  end 
   
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a DynamoDB event with Lambda using Rust.
use lambda_runtime::{service_fn, tracing, Error, LambdaEvent};
use aws_lambda_events::{ 
    event::dynamodb::{Event, EventRecord}, 
   };
// Built with the following dependencies:
//lambda_runtime = "0.11.1"
//serde_json = "1.0"
//tokio = { version = "1", features = ["macros"] }
//tracing = { version = "0.1", features = ["log"] }
Tutorial
1366

AWS Lambda
Developer Guide
//tracing-subscriber = { version = "0.3", default-features = false, features = 
 ["fmt"] }
//aws_lambda_events = "0.15.0"
async fn function_handler(event: LambdaEvent<Event>) ->Result<(), Error> { 
     
    let records = &event.payload.records; 
    tracing::info!("event payload: {:?}",records); 
    if records.is_empty() { 
        tracing::info!("No records found. Exiting."); 
        return Ok(()); 
    } 
    for record in records{ 
        log_dynamo_dbrecord(record); 
    } 
    tracing::info!("Dynamo db records processed"); 
    // Prepare the response 
    Ok(())
}
fn log_dynamo_dbrecord(record: &EventRecord)-> Result<(), Error>{ 
    tracing::info!("EventId: {}", record.event_id); 
    tracing::info!("EventName: {}", record.event_name); 
    tracing::info!("DynamoDB Record: {:?}", record.change ); 
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
    .with_max_level(tracing::Level::INFO) 
    .with_target(false) 
    .without_time() 
    .init(); 
    let func = service_fn(function_handler); 
    lambda_runtime::run(func).await?; 
    Ok(()) 
     
Tutorial
1367

AWS Lambda
Developer Guide
}
To create the function
1.
Copy the sample code into a ﬁle named example.js.
2.
Create a deployment package.
zip function.zip example.js
3.
Create a Lambda function with the create-function command.
aws lambda create-function --function-name ProcessDynamoDBRecords \ 
    --zip-file fileb://function.zip --handler example.handler --runtime nodejs18.x 
 \ 
    --role arn:aws:iam::111122223333:role/lambda-dynamodb-role
Test the Lambda function
In this step, you invoke your Lambda function manually using the invoke AWS Lambda CLI 
command and the following sample DynamoDB event. Copy the following into a ﬁle named
input.txt.
Example input.txt
{ 
   "Records":[ 
      { 
         "eventID":"1", 
         "eventName":"INSERT", 
         "eventVersion":"1.0", 
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "NewImage":{ 
Tutorial
1368

AWS Lambda
Developer Guide
               "Message":{ 
                  "S":"New item!" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "SequenceNumber":"111", 
            "SizeBytes":26, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
         }, 
         "eventSourceARN":"stream-ARN" 
      }, 
      { 
         "eventID":"2", 
         "eventName":"MODIFY", 
         "eventVersion":"1.0", 
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "NewImage":{ 
               "Message":{ 
                  "S":"This item has changed" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "OldImage":{ 
               "Message":{ 
                  "S":"New item!" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "SequenceNumber":"222", 
            "SizeBytes":59, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
Tutorial
1369

AWS Lambda
Developer Guide
         }, 
         "eventSourceARN":"stream-ARN" 
      }, 
      { 
         "eventID":"3", 
         "eventName":"REMOVE", 
         "eventVersion":"1.0", 
         "eventSource":"aws:dynamodb", 
         "awsRegion":"us-east-1", 
         "dynamodb":{ 
            "Keys":{ 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "OldImage":{ 
               "Message":{ 
                  "S":"This item has changed" 
               }, 
               "Id":{ 
                  "N":"101" 
               } 
            }, 
            "SequenceNumber":"333", 
            "SizeBytes":38, 
            "StreamViewType":"NEW_AND_OLD_IMAGES" 
         }, 
         "eventSourceARN":"stream-ARN" 
      } 
   ]
}
Run the following invoke command.
aws lambda invoke --function-name ProcessDynamoDBRecords \ 
    --cli-binary-format raw-in-base64-out \ 
    --payload file://input.txt outputfile.txt
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the default 
setting, run aws configure set cli-binary-format raw-in-base64-out. For more 
information, see AWS CLI supported global command line options in the AWS Command Line 
Interface User Guide for Version 2.
Tutorial
1370

AWS Lambda
Developer Guide
The function returns the string message in the response body.
Verify the output in the outputfile.txt ﬁle.
Create a DynamoDB table with a stream enabled
Create an Amazon DynamoDB table with a stream enabled.
To create a DynamoDB table
1.
Open the DynamoDB console.
2.
Choose Create table.
3.
Create a table with the following settings.
• Table name – lambda-dynamodb-stream
• Primary key – id (string)
4.
Choose Create.
To enable streams
1.
Open the DynamoDB console.
2.
Choose Tables.
3.
Choose the lambda-dynamodb-stream table.
4.
Under Exports and streams, choose DynamoDB stream details.
5.
Choose Turn on.
6.
For View type, choose Key attributes only.
7.
Choose Turn on stream.
Write down the stream ARN. You need this in the next step when you associate the stream with 
your Lambda function. For more information on enabling streams, see Capturing table activity with 
DynamoDB Streams.
Add an event source in AWS Lambda
Create an event source mapping in AWS Lambda. This event source mapping associates the 
DynamoDB stream with your Lambda function. After you create this event source mapping, AWS 
Lambda starts polling the stream.
Tutorial
1371

AWS Lambda
Developer Guide
Run the following AWS CLI create-event-source-mapping command. After the command 
runs, note down the UUID. You'll need this UUID to refer to the event source mapping in any 
commands, for example, when deleting the event source mapping.
aws lambda create-event-source-mapping --function-name ProcessDynamoDBRecords \ 
    --batch-size 100 --starting-position LATEST --event-source DynamoDB-stream-arn
This creates a mapping between the speciﬁed DynamoDB stream and the Lambda function. 
You can associate a DynamoDB stream with multiple Lambda functions, and associate the same 
Lambda function with multiple streams. However, the Lambda functions will share the read 
throughput for the stream they share.
You can get the list of event source mappings by running the following command.
aws lambda list-event-source-mappings
The list returns all of the event source mappings you created, and for each mapping it shows 
the LastProcessingResult, among other things. This ﬁeld is used to provide an informative 
message if there are any problems. Values such as No records processed (indicates that AWS 
Lambda has not started polling or that there are no records in the stream) and OK (indicates AWS 
Lambda successfully read records from the stream and invoked your Lambda function) indicate 
that there are no issues. If there are issues, you receive an error message.
If you have a lot of event source mappings, use the function name parameter to narrow down the 
results.
aws lambda list-event-source-mappings --function-name ProcessDynamoDBRecords
Test the setup
Test the end-to-end experience. As you perform table updates, DynamoDB writes event records to 
the stream. As AWS Lambda polls the stream, it detects new records in the stream and invokes your 
Lambda function on your behalf by passing events to the function.
1. In the DynamoDB console, add, update, and delete items to the table. DynamoDB writes records 
of these actions to the stream.
2. AWS Lambda polls the stream and when it detects updates to the stream, it invokes your 
Lambda function by passing in the event data it ﬁnds in the stream.
Tutorial
1372

AWS Lambda
Developer Guide
3. Your function runs and creates logs in Amazon CloudWatch. You can verify the logs reported in 
the Amazon CloudWatch console.
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the DynamoDB table
1.
Open the Tables page of the DynamoDB console.
2.
Select the table you created.
3.
Choose Delete.
4.
Enter delete in the text box.
5.
Choose Delete table.
Tutorial
1373

AWS Lambda
Developer Guide
Process Amazon EC2 lifecycle events with a Lambda function
You can use AWS Lambda to process lifecycle events from Amazon Elastic Compute Cloud and 
manage Amazon EC2 resources. Amazon EC2 sends events to Amazon EventBridge (CloudWatch 
Events) for lifecycle events such as when an instance changes state, when an Amazon Elastic Block 
Store volume snapshot completes, or when a spot instance is scheduled to be terminated. You 
conﬁgure EventBridge (CloudWatch Events) to forward those events to a Lambda function for 
processing.
EventBridge (CloudWatch Events) invokes your Lambda function asynchronously with the event 
document from Amazon EC2.
Example instance lifecycle event
{ 
    "version": "0", 
    "id": "b6ba298a-7732-2226-xmpl-976312c1a050", 
    "detail-type": "EC2 Instance State-change Notification", 
    "source": "aws.ec2", 
    "account": "111122223333", 
    "time": "2019-10-02T17:59:30Z", 
    "region": "us-east-1", 
    "resources": [ 
        "arn:aws:ec2:us-east-1:111122223333:instance/i-0c314xmplcd5b8173" 
    ], 
    "detail": { 
        "instance-id": "i-0c314xmplcd5b8173", 
        "state": "running" 
    }
}
For details on conﬁguring events, see Invoke a Lambda function on a schedule. For an example 
function that processes Amazon EBS snapshot notiﬁcations, see EventBridge Scheduler for Amazon 
EBS.
You can also use the AWS SDK to manage instances and other resources with the Amazon EC2 API.
Granting permissions to EventBridge (CloudWatch Events)
To process lifecycle events from Amazon EC2, EventBridge (CloudWatch Events) needs permission 
to invoke your function. This permission comes from the function's resource-based policy. If 
EC2
1374

AWS Lambda
Developer Guide
you use the EventBridge (CloudWatch Events) console to conﬁgure an event trigger, the console 
updates the resource-based policy on your behalf. Otherwise, add a statement like the following:
Example resource-based policy statement for Amazon EC2 lifecycle notiﬁcations
{ 
  "Sid": "ec2-events", 
  "Effect": "Allow", 
  "Principal": { 
    "Service": "events.amazonaws.com" 
  }, 
  "Action": "lambda:InvokeFunction", 
  "Resource": "arn:aws:lambda:us-east-1:12456789012:function:my-function", 
  "Condition": { 
    "ArnLike": { 
      "AWS:SourceArn": "arn:aws:events:us-east-1:12456789012:rule/*" 
    } 
  }
}
To add a statement, use the add-permission AWS CLI command.
aws lambda add-permission --action lambda:InvokeFunction --statement-id ec2-events \
--principal events.amazonaws.com --function-name my-function --source-arn 
 'arn:aws:events:us-east-1:12456789012:rule/*'
If your function uses the AWS SDK to manage Amazon EC2 resources, add Amazon EC2 permissions 
to the function's execution role.
Granting permissions to EventBridge (CloudWatch Events)
1375

AWS Lambda
Developer Guide
Process Application Load Balancer requests with Lambda
You can use a Lambda function to process requests from an Application Load Balancer. Elastic 
Load Balancing supports Lambda functions as a target for an Application Load Balancer. Use load 
balancer rules to route HTTP requests to a function, based on path or header values. Process the 
request and return an HTTP response from your Lambda function.
Elastic Load Balancing invokes your Lambda function synchronously with an event that contains 
the request body and metadata.
Example Application Load Balancer request event
{ 
    "requestContext": { 
        "elb": { 
            "targetGroupArn": "arn:aws:elasticloadbalancing:us-
east-1:123456789012:targetgroup/lambda-279XGJDqGZ5rsrHC2Fjr/49e9d65c45c6791a" 
        } 
    }, 
    "httpMethod": "GET", 
    "path": "/lambda", 
    "queryStringParameters": { 
        "query": "1234ABCD" 
    }, 
    "headers": { 
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/
webp,image/apng,*/*;q=0.8", 
        "accept-encoding": "gzip", 
        "accept-language": "en-US,en;q=0.9", 
        "connection": "keep-alive", 
        "host": "lambda-alb-123578498.us-east-1.elb.amazonaws.com", 
        "upgrade-insecure-requests": "1", 
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 
 (KHTML, like Gecko) Chrome/71.0.3578.98 Safari/537.36", 
        "x-amzn-trace-id": "Root=1-5c536348-3d683b8b04734faae651f476", 
        "x-forwarded-for": "72.12.164.125", 
        "x-forwarded-port": "80", 
        "x-forwarded-proto": "http", 
        "x-imforwards": "20" 
    }, 
    "body": "", 
    "isBase64Encoded": False
Elastic Load Balancing (Application Load Balancer)
1376

AWS Lambda
Developer Guide
}
Your function processes the event and returns a response document to the load balancer in JSON. 
Elastic Load Balancing converts the document to an HTTP success or error response and returns it 
to the user.
Example response document format
{ 
    "statusCode": 200, 
    "statusDescription": "200 OK", 
    "isBase64Encoded": False, 
    "headers": { 
        "Content-Type": "text/html" 
    }, 
    "body": "<h1>Hello from Lambda!</h1>"
}
To conﬁgure an Application Load Balancer as a function trigger, grant Elastic Load Balancing 
permission to run the function, create a target group that routes requests to the function, and add 
a rule to the load balancer that sends requests to the target group.
Use the add-permission command to add a permission statement to your function's resource-
based policy.
aws lambda add-permission --function-name alb-function \
--statement-id load-balancer --action "lambda:InvokeFunction" \
--principal elasticloadbalancing.amazonaws.com
You should see the following output:
{ 
    "Statement": "{\"Sid\":\"load-balancer\",\"Effect\":\"Allow\",\"Principal\":
{\"Service\":\"elasticloadbalancing.amazonaws.com\"},\"Action\":\"lambda:InvokeFunction
\",\"Resource\":\"arn:aws:lambda:us-west-2:123456789012:function:alb-function\"}"
}
For instructions on conﬁguring the Application Load Balancer listener and target group, see
Lambda functions as a target in the User Guide for Application Load Balancers.
Elastic Load Balancing (Application Load Balancer)
1377

AWS Lambda
Developer Guide
Invoke a Lambda function on a schedule
Amazon EventBridge Scheduler is a serverless scheduler that allows you to create, run, and manage 
tasks from one central, managed service. With EventBridge Scheduler, you can create schedules 
using cron and rate expressions for recurring patterns, or conﬁgure one-time invocations. You can 
set up ﬂexible time windows for delivery, deﬁne retry limits, and set the maximum retention time 
for unprocessed events.
When you set up EventBridge Scheduler with Lambda, EventBridge Scheduler invokes your Lambda 
function asynchronously. This page explains how to use EventBridge Scheduler to invoke a Lambda 
function on a schedule.
Set up the execution role
When you create a new schedule, EventBridge Scheduler must have permission to invoke its target 
API operation on your behalf. You grant these permissions to EventBridge Scheduler using an
execution role. The permission policy you attach to your schedule's execution role deﬁnes the 
required permissions. These permissions depend on the target API you want EventBridge Scheduler 
to invoke.
When you use the EventBridge Scheduler console to create a schedule, as in the following 
procedure, EventBridge Scheduler automatically sets up an execution role based on your selected 
target. If you want to create a schedule using one of the EventBridge Scheduler SDKs, the AWS 
CLI, or AWS CloudFormation, you must have an existing execution role that grants the permissions 
EventBridge Scheduler requires to invoke a target. For more information about manually setting up 
an execution role for your schedule, see Setting up an execution role in the EventBridge Scheduler 
User Guide.
Create a schedule
To create a schedule by using the console
1.
Open the Amazon EventBridge Scheduler console at https://console.aws.amazon.com/
scheduler/home.
2.
On the Schedules page, choose Create schedule.
3.
On the Specify schedule detail page, in the Schedule name and description section, do the 
following:
Invoke using an EventBridge Scheduler
1378

AWS Lambda
Developer Guide
a.
For Schedule name, enter a name for your schedule. For example, MyTestSchedule.
b.
(Optional) For Description, enter a description for your schedule. For example, My first 
schedule.
c.
For Schedule group, choose a schedule group from the dropdown list. If you don't have a 
group, choose default. To create a schedule group, choose create your own schedule.
You use schedule groups to add tags to groups of schedules.
4.
•
Choose your schedule options.
Occurrence
Do this...
One-time schedule
A one-time schedule 
invokes a target only once 
at the date and time that 
you specify.
For Date and time, do the 
following:
• Enter a valid date in
YYYY/MM/DD  format.
• Enter a timestamp in 24-
hour hh:mm format.
• For Timezone, choose 
the timezone.
Recurring schedule
A recurring schedule 
invokes a target at a rate 
that you specify using a
cron expression or rate 
expression.
a. For Schedule type, do 
one of the following:
• To use a cron 
expression to deﬁne 
the schedule, choose
Cron-based schedule
and enter the cron 
expression.
• To use a rate 
expression to deﬁne 
the schedule, choose
Rate-based schedule
and enter the rate 
expression.
Create a schedule
1379

AWS Lambda
Developer Guide
Occurrence
Do this...
For more informati 
on about cron and 
rate expressions, 
see Schedule types 
on EventBridge 
Scheduler in the
Amazon EventBridge 
Scheduler User Guide.
b. For Flexible time 
window, choose Oﬀ to 
turn oﬀ the option, or 
choose one of the pre-
deﬁned time windows. 
For example, if you 
choose 15 minutes
and you set a recurring 
 schedule to invoke its 
target once every hour, 
the schedule runs within 
15 minutes after the 
start of every hour.
5.
(Optional) If you chose Recurring schedule in the previous step, in the Timeframe section, do 
the following:
a.
For Timezone, choose a timezone.
b.
For Start date and time, enter a valid date in YYYY/MM/DD format, and then specify a 
timestamp in 24-hour hh:mm format.
c.
For End date and time, enter a valid date in YYYY/MM/DD format, and then specify a 
timestamp in 24-hour hh:mm format.
6.
Choose Next.
7.
On the Select target page, choose the AWS API operation that EventBridge Scheduler invokes:
a.
Choose AWS Lambda Invoke.
Create a schedule
1380

AWS Lambda
Developer Guide
b.
In the Invoke section, select a function or choose Create new Lambda function.
c.
(Optional) Enter a JSON payload. If you don't enter a payload, EventBridge Scheduler uses 
an empty event to invoke the function.
8.
Choose Next.
9.
On the Settings page, do the following:
a.
To turn on the schedule, under Schedule state, toggle Enable schedule.
b.
To conﬁgure a retry policy for your schedule, under Retry policy and dead-letter queue 
(DLQ), do the following:
• Toggle Retry.
• For Maximum age of event, enter the maximum hour(s) and min(s) that EventBridge 
Scheduler must keep an unprocessed event.
• The maximum time is 24 hours.
• For Maximum retries, enter the maximum number of times EventBridge Scheduler 
retries the schedule if the target returns an error.
The maximum value is 185 retries.
With retry policies, if a schedule fails to invoke its target, EventBridge Scheduler re-runs 
the schedule. If conﬁgured, you must set the maximum retention time and retries for the 
schedule.
c.
Choose where EventBridge Scheduler stores undelivered events.
Dead-letter queue (DLQ)
option
Do this...
Don't store
Choose None.
Store the event in the 
same AWS account 
where you're creating the 
schedule
a. Choose Select an 
Amazon SQS queue in 
my AWS account as a 
DLQ.
Create a schedule
1381

AWS Lambda
Developer Guide
Dead-letter queue (DLQ)
option
Do this...
b. Choose the Amazon 
Resource Name (ARN) of 
the Amazon SQS queue.
Store the event in a 
diﬀerent AWS account 
from where you're creating 
the schedule
a. Choose Specify an 
Amazon SQS queue in 
other AWS accounts as 
a DLQ.
b. Enter the Amazon 
Resource Name (ARN) of 
the Amazon SQS queue.
d.
To use a customer managed key to encrypt your target input, under Encryption, choose
Customize encryption settings (advanced).
If you choose this option, enter an existing KMS key ARN or choose Create an AWS KMS 
key to navigate to the AWS KMS console. For more information about how EventBridge 
Scheduler encrypts your data at rest, see Encryption at rest in the Amazon EventBridge 
Scheduler User Guide.
e.
To have EventBridge Scheduler create a new execution role for you, choose Create new 
role for this schedule. Then, enter a name for Role name. If you choose this option, 
EventBridge Scheduler attaches the required permissions necessary for your templated 
target to the role.
10. Choose Next.
11. In the Review and create schedule page, review the details of your schedule. In each section, 
choose Edit to go back to that step and edit its details.
12. Choose Create schedule.
You can view a list of your new and existing schedules on the Schedules page. Under the
Status column, verify that your new schedule is Enabled.
To conﬁrm that EventBridge Scheduler invoked the function, check the function's Amazon 
CloudWatch logs.
Create a schedule
1382

AWS Lambda
Developer Guide
Related resources
For more information about EventBridge Scheduler, see the following:
• EventBridge Scheduler User Guide
• EventBridge Scheduler API Reference
• EventBridge Scheduler Pricing
Related resources
1383

AWS Lambda
Developer Guide
Using AWS Lambda with AWS IoT
AWS IoT provides secure communication between internet-connected devices (such as sensors) and 
the AWS Cloud. This makes it possible for you to collect, store, and analyze telemetry data from 
multiple devices.
You can create AWS IoT rules for your devices to interact with AWS services. The AWS IoT Rules 
Engine provides a SQL-based language to select data from message payloads and send the data 
to other services, such as Amazon S3, Amazon DynamoDB, and AWS Lambda. You deﬁne a rule to 
invoke a Lambda function when you want to invoke another AWS service or a third-party service.
When an incoming IoT message triggers the rule, AWS IoT invokes your Lambda function
asynchronously and passes data from the IoT message to the function.
The following example shows a moisture reading from a greenhouse sensor. The row and pos
values identify the location of the sensor. This example event is based on the greenhouse type in 
the AWS IoT Rules tutorials.
Example AWS IoT message event
{ 
    "row" : "10", 
    "pos" : "23", 
    "moisture" : "75"
}
For asynchronous invocation, Lambda queues the message and retries if your function returns 
an error. Conﬁgure your function with a destination to retain events that your function could not 
process.
You need to grant permission for the AWS IoT service to invoke your Lambda function. Use the
add-permission command to add a permission statement to your function's resource-based 
policy.
aws lambda add-permission --function-name my-function \
--statement-id iot-events --action "lambda:InvokeFunction" --principal 
 iot.amazonaws.com
You should see the following output:
IoT
1384

AWS Lambda
Developer Guide
{ 
    "Statement": "{\"Sid\":\"iot-events\",\"Effect\":\"Allow\",\"Principal\":
{\"Service\":\"iot.amazonaws.com\"},\"Action\":\"lambda:InvokeFunction\",\"Resource\":
\"arn:aws:lambda:us-east-1:123456789012:function:my-function\"}"
}
 
For more information about how to use Lambda with AWS IoT, see Creating an AWS Lambda rule.
IoT
1385

AWS Lambda
Developer Guide
How Lambda processes records from Amazon Kinesis Data 
Streams
You can use a Lambda function to process records in an Amazon Kinesis data stream. You can map 
a Lambda function to a Kinesis Data Streams shared-throughput consumer (standard iterator), 
or to a dedicated-throughput consumer with enhanced fan-out. For standard iterators, Lambda 
polls each shard in your Kinesis stream for records using HTTP protocol. The event source mapping 
shares read throughput with other consumers of the shard.
For details about Kinesis data streams, see Reading Data from Amazon Kinesis Data Streams.
Note
Kinesis charges for each shard and, for enhanced fan-out, data read from the stream. For 
pricing details, see Amazon Kinesis pricing.
Topics
• Polling and batching streams
• Example event
• Process Amazon Kinesis Data Streams records with Lambda
• Conﬁguring partial batch response with Kinesis Data Streams and Lambda
• Retain discarded batch records for a Kinesis Data Streams event source in Lambda
• Implementing stateful Kinesis Data Streams processing in Lambda
• Lambda parameters for Amazon Kinesis Data Streams event source mappings
• Using event ﬁltering with a Kinesis event source
• Tutorial: Using Lambda with Kinesis Data Streams
Polling and batching streams
Lambda reads records from the data stream and invokes your function synchronously with an 
event that contains stream records. Lambda reads records in batches and invokes your function to 
process records from the batch. Each batch contains records from a single shard/data stream.
Kinesis Data Streams
1386

AWS Lambda
Developer Guide
For standard Kinesis data streams, Lambda polls shards in your stream for records at a rate of once 
per second for each shard. For Kinesis enhanced fan-out, Lambda uses an HTTP/2 connection to 
listen for records being pushed from Kinesis. When records are available, Lambda invokes your 
function and waits for the result.
By default, Lambda invokes your function as soon as records are available. If the batch that 
Lambda reads from the event source has only one record in it, Lambda sends only one record to 
the function. To avoid invoking the function with a small number of records, you can tell the event 
source to buﬀer records for up to 5 minutes by conﬁguring a batching window. Before invoking the 
function, Lambda continues to read records from the event source until it has gathered a full batch, 
the batching window expires, or the batch reaches the payload limit of 6 MB. For more information, 
see Batching behavior.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
Lambda doesn't wait for any conﬁgured extensions to complete before sending the next batch 
for processing. In other words, your extensions may continue to run as Lambda processes the next 
batch of records. This can cause throttling issues if you breach any of your account's concurrency
settings or limits. To detect whether this is a potential issue, monitor your functions and check 
whether you're seeing higher concurrency metrics than expected for your event source mapping. 
Due to short times in between invokes, Lambda may brieﬂy report higher concurrency usage than 
the number of shards. This can be true even for Lambda functions without extensions.
Conﬁgure the ParallelizationFactor setting to process one shard of a Kinesis data stream with more 
than one Lambda invocation simultaneously. You can specify the number of concurrent batches 
that Lambda polls from a shard via a parallelization factor from 1 (default) to 10. For example, 
when you set ParallelizationFactor to 2, you can have 200 concurrent Lambda invocations 
at maximum to process 100 Kinesis data shards (though in practice, you may see diﬀerent values 
for the ConcurrentExecutions metric). This helps scale up the processing throughput when the 
data volume is volatile and the IteratorAge is high. When you increase the number of concurrent 
batches per shard, Lambda still ensures in-order processing at the partition-key level.
Polling and batching streams
1387

AWS Lambda
Developer Guide
You can also use ParallelizationFactor with Kinesis aggregation. The behavior of the event 
source mapping depends on whether you're using enhanced fan-out:
• Without enhanced fan-out: All of the events inside an aggregated event must have the same 
partition key. The partition key must also match that of the aggregated event. If the events 
inside the aggregated event have diﬀerent partition keys, Lambda cannot guarantee in-order 
processing of the events by partition key.
• With enhanced fan-out: First, Lambda decodes the aggregated event into its individual events. 
The aggregated event can have a diﬀerent partition key than events it contains. However, events 
that don't correspond to the partition key are dropped and lost. Lambda doesn't process these 
events, and doesn't send them to a conﬁgured failure destination.
Example event
Example
{ 
    "Records": [ 
        { 
            "kinesis": { 
                "kinesisSchemaVersion": "1.0", 
                "partitionKey": "1", 
                "sequenceNumber": 
 "49590338271490256608559692538361571095921575989136588898", 
                "data": "SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
                "approximateArrivalTimestamp": 1545084650.987 
            }, 
            "eventSource": "aws:kinesis", 
            "eventVersion": "1.0", 
            "eventID": 
 "shardId-000000000006:49590338271490256608559692538361571095921575989136588898", 
            "eventName": "aws:kinesis:record", 
            "invokeIdentityArn": "arn:aws:iam::123456789012:role/lambda-role", 
            "awsRegion": "us-east-2", 
            "eventSourceARN": "arn:aws:kinesis:us-east-2:123456789012:stream/lambda-
stream" 
        }, 
        { 
            "kinesis": { 
                "kinesisSchemaVersion": "1.0", 
                "partitionKey": "1", 
Example event
1388

AWS Lambda
Developer Guide
                "sequenceNumber": 
 "49590338271490256608559692540925702759324208523137515618", 
                "data": "VGhpcyBpcyBvbmx5IGEgdGVzdC4=", 
                "approximateArrivalTimestamp": 1545084711.166 
            }, 
            "eventSource": "aws:kinesis", 
            "eventVersion": "1.0", 
            "eventID": 
 "shardId-000000000006:49590338271490256608559692540925702759324208523137515618", 
            "eventName": "aws:kinesis:record", 
            "invokeIdentityArn": "arn:aws:iam::123456789012:role/lambda-role", 
            "awsRegion": "us-east-2", 
            "eventSourceARN": "arn:aws:kinesis:us-east-2:123456789012:stream/lambda-
stream" 
        } 
    ]
}
Process Amazon Kinesis Data Streams records with Lambda
To process Amazon Kinesis Data Streams records with Lambda, create a consumer for your stream 
and then create a Lambda event source mapping.
Conﬁguring your data stream and function
Your Lambda function is a consumer application for your data stream. It processes one batch 
of records at a time from each shard. You can map a Lambda function to a shared-throughput 
consumer (standard iterator), or to a dedicated-throughput consumer with enhanced fan-out.
• Standard iterator: Lambda polls each shard in your Kinesis stream for records at a base rate of 
once per second. When more records are available, Lambda keeps processing batches until the 
function catches up with the stream. The event source mapping shares read throughput with 
other consumers of the shard.
• Enhanced fan-out: To minimize latency and maximize read throughput, create a data stream 
consumer with enhanced fan-out. Enhanced fan-out consumers get a dedicated connection to 
each shard that doesn't impact other applications reading from the stream. Stream consumers 
use HTTP/2 to reduce latency by pushing records to Lambda over a long-lived connection 
and by compressing request headers. You can create a stream consumer with the Kinesis
RegisterStreamConsumer API.
Create mapping
1389

AWS Lambda
Developer Guide
aws kinesis register-stream-consumer \
--consumer-name con1 \
--stream-arn arn:aws:kinesis:us-east-2:123456789012:stream/lambda-stream
You should see the following output:
{ 
    "Consumer": { 
        "ConsumerName": "con1", 
        "ConsumerARN": "arn:aws:kinesis:us-east-2:123456789012:stream/lambda-stream/
consumer/con1:1540591608", 
        "ConsumerStatus": "CREATING", 
        "ConsumerCreationTimestamp": 1540591608.0 
    }
}
To increase the speed at which your function processes records, add shards to your data stream. 
Lambda processes records in each shard in order. It stops processing additional records in a shard if 
your function returns an error. With more shards, there are more batches being processed at once, 
which lowers the impact of errors on concurrency.
If your function can't scale up to handle the total number of concurrent batches, request a quota 
increase or reserve concurrency for your function.
Create an event source mapping to invoke a Lambda function
To invoke your Lambda function with records from your data stream, create an event source 
mapping. You can create multiple event source mappings to process the same data with multiple 
Lambda functions, or to process items from multiple data streams with a single function. When 
processing items from multiple streams, each batch contains records from only a single shard or 
stream.
You can conﬁgure event source mappings to process records from a stream in a diﬀerent AWS 
account. To learn more, see the section called “Cross-account mappings”.
Before you create an event source mapping, you need to give your Lambda function permission 
to read from a Kinesis data stream. Lambda needs the following permissions to manage resources 
related to your Kinesis data stream:
• kinesis:DescribeStream
Create mapping
1390

AWS Lambda
Developer Guide
• kinesis:DescribeStreamSummary
• kinesis:GetRecords
• kinesis:GetShardIterator
• kinesis:ListShards
• kinesis:SubscribeToShard
The AWS managed policy AWSLambdaKinesisExecutionRole includes these permissions. Add this 
managed policy to your function as described in the following procedure.
Note
You don't need the kinesis:ListStreams permission to create and manage event source 
mappings for Kinesis. However, if you create an event source mapping in the console 
and you don't have this permission, you won't be able to select a Kinesis stream from a 
dropdown list and the console will display an error. To create the event source mapping, 
you'll need to manually enter the Amazon Resource Name (ARN) of your stream.
AWS Management Console
To add Kinesis permissions to your function
1.
Open the Functions page of the Lambda console and select your function.
2.
In the Conﬁguration tab, select Permissions.
3.
In the Execution role pane, under Role name, choose the link to your function’s execution 
role. This link opens the page for that role in the IAM console.
4.
In the Permissions policies pane, choose Add permissions, then select Attach policies.
5.
In the search ﬁeld, enter AWSLambdaKinesisExecutionRole.
6.
Select the checkbox next to the policy and choose Add permission.
AWS CLI
To add Kinesis permissions to your function
•
Run the following CLI command to add the AWSLambdaKinesisExecutionRole policy to 
your function’s execution role:
Create mapping
1391

AWS Lambda
Developer Guide
aws iam attach-role-policy \
--role-name MyFunctionRole \
--policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaKinesisExecutionRole
AWS SAM
To add Kinesis permissions to your function
•
In your function’s deﬁnition, add the Policies property as shown in the following 
example:
Resources: 
  MyFunction: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: ./my-function/ 
      Handler: index.handler 
      Runtime: nodejs22.x 
      Policies: 
        - AWSLambdaKinesisExecutionRole
After conﬁguring the required permissions, create the event source mapping.
AWS Management Console
To create the Kinesis event source mapping
1.
Open the Functions page of the Lambda console and select your function.
2.
In the Function overview pane, choose Add trigger.
3.
Under Trigger conﬁguration, for the source, select Kinesis.
4.
Select the Kinesis stream you want to create the event source mapping for and, optionally, 
a consumer of your stream.
5.
(Optional) edit the Batch size, Starting position, and Batch window for your event source 
mapping.
6.
Choose Add.
Create mapping
1392

AWS Lambda
Developer Guide
When creating your event source mapping from the console, your IAM role must have the
kinesis:ListStreams and kinesis:ListStreamConsumers permissions.
AWS CLI
To create the Kinesis event source mapping
•
Run the following CLI command to create a Kinesis event source mapping. Choose your 
own batch size and starting position according to your use case.
aws lambda create-event-source-mapping \
--function-name MyFunction \
--event-source-arn arn:aws:kinesis:us-east-2:123456789012:stream/lambda-stream \
--starting-position LATEST \
--batch-size 100
To specify a batching window, add the --maximum-batching-window-in-seconds option. 
For more information about using this and other parameters, see create-event-source-mapping
in the AWS CLI Command Reference.
AWS SAM
To create the Kinesis event source mapping
•
In your function’s deﬁnition, add the KinesisEvent property as shown in the following 
example:
Resources: 
  MyFunction: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: ./my-function/ 
      Handler: index.handler 
      Runtime: nodejs22.x 
      Policies: 
        - AWSLambdaKinesisExecutionRole 
      Events: 
        KinesisEvent: 
          Type: Kinesis 
          Properties: 
            Stream: !GetAtt MyKinesisStream.Arn 
            StartingPosition: LATEST 
Create mapping
1393

AWS Lambda
Developer Guide
            BatchSize: 100 
  MyKinesisStream: 
    Type: AWS::Kinesis::Stream 
    Properties: 
      ShardCount: 1
To learn more about creating an event source mapping for Kinesis Data Streams in AWS SAM, 
see Kinesis in the AWS Serverless Application Model Developer Guide.
Polling and stream starting position
Be aware that stream polling during event source mapping creation and updates is eventually 
consistent.
• During event source mapping creation, it may take several minutes to start polling events from 
the stream.
• During event source mapping updates, it may take several minutes to stop and restart polling 
events from the stream.
This behavior means that if you specify LATEST as the starting position for the stream, the event 
source mapping could miss events during creation or updates. To ensure that no events are missed, 
specify the stream starting position as TRIM_HORIZON or AT_TIMESTAMP.
Creating a cross-account event source mapping
Amazon Kinesis Data Streams supports resource-based policies. Because of this, you can process 
data ingested into a stream in one AWS account with a Lambda function in another account.
To create an event source mapping for your Lambda function using a Kinesis stream in a diﬀerent 
AWS account, you must conﬁgure the stream using a resource-based policy to give your Lambda 
function permission to read items. To learn how to conﬁgure your stream to allow cross-account 
access, see Sharing access with cross-account AWS Lambda functions in the Amazon Kinesis 
Streams Developer guide.
Once you’ve conﬁgured your stream with a resource-based policy that gives your Lambda function 
the required permissions, create the event source mapping using any of the methods described in 
the previous section.
Create mapping
1394

AWS Lambda
Developer Guide
If you choose to create your event source mapping using the Lambda console, paste the ARN of 
your stream directly into the input ﬁeld. If you want to specify a consumer for your stream, pasting 
the ARN of the consumer automatically populates the stream ﬁeld.
Conﬁguring partial batch response with Kinesis Data Streams and 
Lambda
When consuming and processing streaming data from an event source, by default Lambda 
checkpoints to the highest sequence number of a batch only when the batch is a complete 
success. Lambda treats all other results as a complete failure and retries processing the batch up 
to the retry limit. To allow for partial successes while processing batches from a stream, turn on
ReportBatchItemFailures. Allowing partial successes can help to reduce the number of retries 
on a record, though it doesn’t entirely prevent the possibility of retries in a successful record.
To turn on ReportBatchItemFailures, include the enum value ReportBatchItemFailures
in the FunctionResponseTypes list. This list indicates which response types are enabled for your 
function. You can conﬁgure this list when you create or update an event source mapping.
Report syntax
When conﬁguring reporting on batch item failures, the StreamsEventResponse class is returned 
with a list of batch item failures. You can use a StreamsEventResponse object to return the 
sequence number of the ﬁrst failed record in the batch. You can also create your own custom class 
using the correct response syntax. The following JSON structure shows the required response 
syntax:
{  
  "batchItemFailures": [  
        { 
            "itemIdentifier": "<SequenceNumber>" 
        } 
    ]
}
Note
If the batchItemFailures array contains multiple items, Lambda uses the record with 
the lowest sequence number as the checkpoint. Lambda then retries all records starting 
from that checkpoint.
Batch item failures
1395

AWS Lambda
Developer Guide
Success and failure conditions
Lambda treats a batch as a complete success if you return any of the following:
• An empty batchItemFailure list
• A null batchItemFailure list
• An empty EventResponse
• A null EventResponse
Lambda treats a batch as a complete failure if you return any of the following:
• An empty string itemIdentifier
• A null itemIdentifier
• An itemIdentifier with a bad key name
Lambda retries failures based on your retry strategy.
Bisecting a batch
If your invocation fails and BisectBatchOnFunctionError is turned on, the batch is bisected 
regardless of your ReportBatchItemFailures setting.
When a partial batch success response is received and both BisectBatchOnFunctionError
and ReportBatchItemFailures are turned on, the batch is bisected at the returned sequence 
number and Lambda retries only the remaining records.
Here are some examples of function code that return the list of failed message IDs in the batch:
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using .NET.
Batch item failures
1396

AWS Lambda
Developer Guide
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0 
using System.Text;
using System.Text.Json.Serialization;
using Amazon.Lambda.Core;
using Amazon.Lambda.KinesisEvents;
using AWS.Lambda.Powertools.Logging;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace KinesisIntegration;
public class Function
{ 
    // Powertools Logger requires an environment variables against your function 
    // POWERTOOLS_SERVICE_NAME 
    [Logging(LogEvent = true)] 
    public async Task<StreamsEventResponse> FunctionHandler(KinesisEvent evnt, 
 ILambdaContext context) 
    { 
        if (evnt.Records.Count == 0) 
        { 
            Logger.LogInformation("Empty Kinesis Event received"); 
            return new StreamsEventResponse(); 
        } 
        foreach (var record in evnt.Records) 
        { 
            try 
            { 
                Logger.LogInformation($"Processed Event with EventId: 
 {record.EventId}"); 
                string data = await GetRecordDataAsync(record.Kinesis, context); 
                Logger.LogInformation($"Data: {data}"); 
                // TODO: Do interesting work based on the new data 
            } 
            catch (Exception ex) 
            { 
                Logger.LogError($"An error occurred {ex.Message}"); 
Batch item failures
1397

AWS Lambda
Developer Guide
                /* Since we are working with streams, we can return the failed 
 item immediately. 
                   Lambda will immediately begin to retry processing from this 
 failed item onwards. */ 
                return new StreamsEventResponse 
                { 
                    BatchItemFailures = new 
 List<StreamsEventResponse.BatchItemFailure> 
                    { 
                        new StreamsEventResponse.BatchItemFailure 
 { ItemIdentifier = record.Kinesis.SequenceNumber } 
                    } 
                }; 
            } 
        } 
        Logger.LogInformation($"Successfully processed {evnt.Records.Count} 
 records."); 
        return new StreamsEventResponse(); 
    } 
    private async Task<string> GetRecordDataAsync(KinesisEvent.Record record, 
 ILambdaContext context) 
    { 
        byte[] bytes = record.Data.ToArray(); 
        string data = Encoding.UTF8.GetString(bytes); 
        await Task.CompletedTask; //Placeholder for actual async work 
        return data; 
    }
}
public class StreamsEventResponse
{ 
    [JsonPropertyName("batchItemFailures")] 
    public IList<BatchItemFailure> BatchItemFailures { get; set; } 
    public class BatchItemFailure 
    { 
        [JsonPropertyName("itemIdentifier")] 
        public string ItemIdentifier { get; set; } 
    }
}
Batch item failures
1398

AWS Lambda
Developer Guide
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "fmt" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(ctx context.Context, kinesisEvent events.KinesisEvent) 
 (map[string]interface{}, error) { 
 batchItemFailures := []map[string]interface{}{} 
 for _, record := range kinesisEvent.Records { 
  curRecordSequenceNumber := "" 
  // Process your record 
  if /* Your record processing condition here */ { 
   curRecordSequenceNumber = record.Kinesis.SequenceNumber 
  } 
  // Add a condition to check if the record processing failed 
  if curRecordSequenceNumber != "" { 
   batchItemFailures = append(batchItemFailures, map[string]interface{}
{"itemIdentifier": curRecordSequenceNumber}) 
  } 
 } 
 kinesisBatchResponse := map[string]interface{}{ 
Batch item failures
1399

AWS Lambda
Developer Guide
  "batchItemFailures": batchItemFailures, 
 } 
 return kinesisBatchResponse, nil
}
func main() { 
 lambda.Start(handler)
}
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.KinesisEvent;
import com.amazonaws.services.lambda.runtime.events.StreamsEventResponse;
import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;
public class ProcessKinesisRecords implements RequestHandler<KinesisEvent, 
 StreamsEventResponse> { 
    @Override 
    public StreamsEventResponse handleRequest(KinesisEvent input, Context 
 context) { 
        List<StreamsEventResponse.BatchItemFailure> batchItemFailures = new 
 ArrayList<>(); 
Batch item failures
1400

AWS Lambda
Developer Guide
        String curRecordSequenceNumber = ""; 
        for (KinesisEvent.KinesisEventRecord kinesisEventRecord : 
 input.getRecords()) { 
            try { 
                //Process your record 
                KinesisEvent.Record kinesisRecord = 
 kinesisEventRecord.getKinesis(); 
                curRecordSequenceNumber = kinesisRecord.getSequenceNumber(); 
            } catch (Exception e) { 
                /* Since we are working with streams, we can return the failed 
 item immediately. 
                   Lambda will immediately begin to retry processing from this 
 failed item onwards. */ 
                batchItemFailures.add(new 
 StreamsEventResponse.BatchItemFailure(curRecordSequenceNumber)); 
                return new StreamsEventResponse(batchItemFailures); 
            } 
        } 
        
       return new StreamsEventResponse(batchItemFailures);    
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Javascript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
exports.handler = async (event, context) => { 
  for (const record of event.Records) { 
Batch item failures
1401

AWS Lambda
Developer Guide
    try { 
      console.log(`Processed Kinesis Event - EventID: ${record.eventID}`); 
      const recordData = await getRecordDataAsync(record.kinesis); 
      console.log(`Record Data: ${recordData}`); 
      // TODO: Do interesting work based on the new data 
    } catch (err) { 
      console.error(`An error occurred ${err}`); 
      /* Since we are working with streams, we can return the failed item 
 immediately. 
            Lambda will immediately begin to retry processing from this failed 
 item onwards. */ 
      return { 
        batchItemFailures: [{ itemIdentifier: record.kinesis.sequenceNumber }], 
      }; 
    } 
  } 
  console.log(`Successfully processed ${event.Records.length} records.`); 
  return { batchItemFailures: [] };
};
async function getRecordDataAsync(payload) { 
  var data = Buffer.from(payload.data, "base64").toString("utf-8"); 
  await Promise.resolve(1); //Placeholder for actual async work 
  return data;
}
Reporting Kinesis batch item failures with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { 
  KinesisStreamEvent, 
  Context, 
  KinesisStreamHandler, 
  KinesisStreamRecordPayload, 
  KinesisStreamBatchResponse,
} from "aws-lambda";
import { Buffer } from "buffer";
import { Logger } from "@aws-lambda-powertools/logger";
const logger = new Logger({ 
  logLevel: "INFO", 
Batch item failures
1402

AWS Lambda
Developer Guide
  serviceName: "kinesis-stream-handler-sample",
});
export const functionHandler: KinesisStreamHandler = async ( 
  event: KinesisStreamEvent, 
  context: Context
): Promise<KinesisStreamBatchResponse> => { 
  for (const record of event.Records) { 
    try { 
      logger.info(`Processed Kinesis Event - EventID: ${record.eventID}`); 
      const recordData = await getRecordDataAsync(record.kinesis); 
      logger.info(`Record Data: ${recordData}`); 
      // TODO: Do interesting work based on the new data 
    } catch (err) { 
      logger.error(`An error occurred ${err}`); 
      /* Since we are working with streams, we can return the failed item 
 immediately. 
            Lambda will immediately begin to retry processing from this failed 
 item onwards. */ 
      return { 
        batchItemFailures: [{ itemIdentifier: record.kinesis.sequenceNumber }], 
      }; 
    } 
  } 
  logger.info(`Successfully processed ${event.Records.length} records.`); 
  return { batchItemFailures: [] };
};
async function getRecordDataAsync( 
  payload: KinesisStreamRecordPayload
): Promise<string> { 
  var data = Buffer.from(payload.data, "base64").toString("utf-8"); 
  await Promise.resolve(1); //Placeholder for actual async work 
  return data;
}
Batch item failures
1403

AWS Lambda
Developer Guide
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using PHP.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
<?php
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\Kinesis\KinesisEvent;
use Bref\Event\Handler as StdHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler implements StdHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
    public function handle(mixed $event, Context $context): array 
    { 
        $kinesisEvent = new KinesisEvent($event); 
        $this->logger->info("Processing records"); 
        $records = $kinesisEvent->getRecords(); 
Batch item failures
1404

AWS Lambda
Developer Guide
        $failedRecords = []; 
        foreach ($records as $record) { 
            try { 
                $data = $record->getData(); 
                $this->logger->info(json_encode($data)); 
                // TODO: Do interesting work based on the new data 
            } catch (Exception $e) { 
                $this->logger->error($e->getMessage()); 
                // failed processing the record 
                $failedRecords[] = $record->getSequenceNumber(); 
            } 
        } 
        $totalRecords = count($records); 
        $this->logger->info("Successfully processed $totalRecords records"); 
        // change format for the response 
        $failures = array_map( 
            fn(string $sequenceNumber) => ['itemIdentifier' => $sequenceNumber], 
            $failedRecords 
        ); 
        return [ 
            'batchItemFailures' => $failures 
        ]; 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Python.
Batch item failures
1405

AWS Lambda
Developer Guide
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def handler(event, context): 
    records = event.get("Records") 
    curRecordSequenceNumber = "" 
     
    for record in records: 
        try: 
            # Process your record 
            curRecordSequenceNumber = record["kinesis"]["sequenceNumber"] 
        except Exception as e: 
            # Return failed record's sequence number 
            return {"batchItemFailures":[{"itemIdentifier": 
 curRecordSequenceNumber}]} 
    return {"batchItemFailures":[]}
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Ruby.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
require 'aws-sdk'
def lambda_handler(event:, context:) 
  batch_item_failures = [] 
  event['Records'].each do |record| 
    begin 
      puts "Processed Kinesis Event - EventID: #{record['eventID']}" 
      record_data = get_record_data_async(record['kinesis']) 
Batch item failures
1406

AWS Lambda
Developer Guide
      puts "Record Data: #{record_data}" 
      # TODO: Do interesting work based on the new data 
    rescue StandardError => err 
      puts "An error occurred #{err}" 
      # Since we are working with streams, we can return the failed item 
 immediately. 
      # Lambda will immediately begin to retry processing from this failed item 
 onwards. 
      return { batchItemFailures: [{ itemIdentifier: record['kinesis']
['sequenceNumber'] }] } 
    end 
  end 
  puts "Successfully processed #{event['Records'].length} records." 
  { batchItemFailures: batch_item_failures }
end
def get_record_data_async(payload) 
  data = Base64.decode64(payload['data']).force_encoding('utf-8') 
  # Placeholder for actual async work 
  sleep(1) 
  data
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Reporting Kinesis batch item failures with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::{ 
    event::kinesis::KinesisEvent, 
    kinesis::KinesisEventRecord, 
    streams::{KinesisBatchItemFailure, KinesisEventResponse},
Batch item failures
1407

AWS Lambda
Developer Guide
};
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
async fn function_handler(event: LambdaEvent<KinesisEvent>) -> 
 Result<KinesisEventResponse, Error> { 
    let mut response = KinesisEventResponse { 
        batch_item_failures: vec![], 
    }; 
    if event.payload.records.is_empty() { 
        tracing::info!("No records found. Exiting."); 
        return Ok(response); 
    } 
    for record in &event.payload.records { 
        tracing::info!( 
            "EventId: {}", 
            record.event_id.as_deref().unwrap_or_default() 
        ); 
        let record_processing_result = process_record(record); 
        if record_processing_result.is_err() { 
            response.batch_item_failures.push(KinesisBatchItemFailure { 
                item_identifier: record.kinesis.sequence_number.clone(), 
            }); 
            /* Since we are working with streams, we can return the failed item 
 immediately. 
            Lambda will immediately begin to retry processing from this failed 
 item onwards. */ 
            return Ok(response); 
        } 
    } 
    tracing::info!( 
        "Successfully processed {} records", 
        event.payload.records.len() 
    ); 
    Ok(response)
}
fn process_record(record: &KinesisEventRecord) -> Result<(), Error> { 
    let record_data = std::str::from_utf8(record.kinesis.data.as_slice()); 
Batch item failures
1408

AWS Lambda
Developer Guide
    if let Some(err) = record_data.err() { 
        tracing::error!("Error: {}", err); 
        return Err(Error::from(err)); 
    } 
    let record_data = record_data.unwrap_or_default(); 
    // do something interesting with the data 
    tracing::info!("Data: {}", record_data); 
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        // disable printing the name of the module in every log line. 
        .with_target(false) 
        // disabling time is handy because CloudWatch will add the ingestion 
 time. 
        .without_time() 
        .init(); 
    run(service_fn(function_handler)).await
}
Retain discarded batch records for a Kinesis Data Streams event source 
in Lambda
Error handling for Kinesis event source mappings depends on whether the error occurs before the 
function is invoked or during function invocation:
• Before invocation: If a Lambda event source mapping is unable to invoke the function due 
to throttling or other issues, it retries until the records expire or exceed the maximum age 
conﬁgured on the event source mapping (MaximumRecordAgeInSeconds).
• During invocation: If the function is invoked but returns an error, Lambda retries until the 
records expire, exceed the maximum age (MaximumRecordAgeInSeconds), or reach the 
conﬁgured retry quota (MaximumRetryAttempts). For function errors, you can also conﬁgure
Error handling
1409

AWS Lambda
Developer Guide
BisectBatchOnFunctionError, which splits a failed batch into two smaller batches, isolating bad 
records and avoiding timeouts. Splitting batches doesn't consume the retry quota.
If the error handling measures fail, Lambda discards the records and continues processing batches 
from the stream. With the default settings, this means that a bad record can block processing 
on the aﬀected shard for up to one week. To avoid this, conﬁgure your function's event source 
mapping with a reasonable number of retries and a maximum record age that ﬁts your use case.
Conﬁguring destinations for failed invocations
To retain records of failed event source mapping invocations, add a destination to your function's 
event source mapping. Each record sent to the destination is a JSON document containing 
metadata about the failed invocation. For Amazon S3 destinations, Lambda also sends the entire 
invocation record along with the metadata. You can conﬁgure any Amazon SNS topic, Amazon SQS 
queue, or S3 bucket as a destination.
With Amazon S3 destinations, you can use the Amazon S3 Event Notiﬁcations feature to receive 
notiﬁcations when objects are uploaded to your destination S3 bucket. You can also conﬁgure S3 
Event Notiﬁcations to invoke another Lambda function to perform automated processing on failed 
batches.
Your execution role must have permissions for the destination:
• For SQS destinations: sqs:SendMessage
• For SNS destinations: sns:Publish
• For S3 bucket destinations:  s3:PutObject and s3:ListBucket
If you've enabled encryption with your own KMS key for an S3 destination, your function's 
execution role must also have permission to call kms:GenerateDataKey. If the KMS key and S3 
bucket destination are in a diﬀerent account from your Lambda function and execution role, 
conﬁgure the KMS key to trust the execution role to allow kms:GenerateDataKey.
To conﬁgure an on-failure destination using the console, follow these steps:
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Under Function overview, choose Add destination.
Error handling
1410

AWS Lambda
Developer Guide
4.
For Source, choose Event source mapping invocation.
5.
For Event source mapping, choose an event source that's conﬁgured for this function.
6.
For Condition, select On failure. For event source mapping invocations, this is the only 
accepted condition.
7.
For Destination type, choose the destination type that Lambda sends invocation records to.
8.
For Destination, choose a resource.
9.
Choose Save.
You can also conﬁgure an on-failure destination using the AWS Command Line Interface (AWS CLI). 
For example, the following create-event-source-mapping command adds an event source mapping 
with an SQS on-failure destination to MyFunction:
aws lambda create-event-source-mapping \
--function-name "MyFunction" \
--event-source-arn arn:aws:kinesis:us-east-2:123456789012:stream/lambda-stream \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sqs:us-
east-1:123456789012:dest-queue"}}'
The following update-event-source-mapping command updates an event source mapping to send 
failed invocation records to an SNS destination after two retry attempts, or if the records are more 
than an hour old.
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
--maximum-retry-attempts 2 \
--maximum-record-age-in-seconds 3600 \
--destination-config '{"OnFailure": {"Destination": "arn:aws:sns:us-
east-1:123456789012:dest-topic"}}'
Updated settings are applied asynchronously and aren't reﬂected in the output until the process 
completes. Use the get-event-source-mapping command to view the current status.
To remove a destination, supply an empty string as the argument to the destination-config
parameter:
aws lambda update-event-source-mapping \
--uuid f89f8514-cdd9-4602-9e1f-01a5b77d449b \
Error handling
1411

AWS Lambda
Developer Guide
--destination-config '{"OnFailure": {"Destination": ""}}'
Security best practices for Amazon S3 destinations
Deleting an S3 bucket that's conﬁgured as a destination without removing the destination from 
your function's conﬁguration can create a security risk. If another user knows your destination 
bucket's name, they can recreate the bucket in their AWS account. Records of failed invocations will 
be sent to their bucket, potentially exposing data from your function.
Warning
To ensure that invocation records from your function can't be sent to an S3 bucket 
in another AWS account, add a condition to your function's execution role that limits
s3:PutObject permissions to buckets in your account.
The following example shows an IAM policy that limits your function's s3:PutObject permissions 
to buckets in your account. This policy also gives Lambda the s3:ListBucket permission it needs 
to use an S3 bucket as a destination.
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Sid": "S3BucketResourceAccountWrite", 
            "Effect": "Allow", 
            "Action": [ 
                "s3:PutObject", 
                "s3:ListBucket" 
            ], 
            "Resource": [ 
                "arn:aws:s3:::*/*", 
                "arn:aws:s3:::*" 
            ], 
            "Condition": { 
                "StringEquals": { 
                    "s3:ResourceAccount": "111122223333"
                } 
            } 
        } 
    ]
Error handling
1412

AWS Lambda
Developer Guide
}
To add a permissions policy to your funcion's execution role using the AWS Management Console 
or AWS CLI, refer to the instructions in the following procedures:
Console
To add a permissions policy to a function's execution role (console)
1.
Open the Functions page of the Lambda console.
2.
Select the Lambda function whose execution role you want to modify.
3.
In the Conﬁguration tab, select Permissions.
4.
In the Execution role tab, select your function's Role name to open the role's IAM console 
page.
5.
Add a permissions policy to the role by doing the following:
a.
In the Permissions policies pane, choose Add permissions and select Create inline 
policy.
b.
In Policy editor, select JSON.
c.
Paste the policy you want to add into the editor (replacing the existing JSON), and 
then choose Next.
d.
Under Policy details, enter a Policy name.
e.
Choose Create policy.
AWS CLI
To add a permissions policy to a function's execution role (CLI)
1.
Create a JSON policy document with the required permissions and save it in a local 
directory.
2.
Use the IAM put-role-policy CLI command to add the permissions to your function's 
execution role. Run the following command from the directory you saved your JSON policy 
document in and replace the role name, policy name, and policy document with your own 
values.
aws iam put-role-policy \
--role-name my_lambda_role \
Error handling
1413

AWS Lambda
Developer Guide
--policy-name LambdaS3DestinationPolicy \
--policy-document file://my_policy.json
Example Amazon SNS and Amazon SQS invocation record
The following example shows what Lambda sends to an SQS queue or SNS topic for a failed Kinesis 
event source invocation. Because Lambda sends only the metadata for these destination types, use 
the streamArn, shardId, startSequenceNumber, and endSequenceNumber ﬁelds to obtain 
the full original record. All of the ﬁelds shown in the KinesisBatchInfo property will always be 
present.
{ 
    "requestContext": { 
        "requestId": "c9b8fa9f-5a7f-xmpl-af9c-0c604cde93a5", 
        "functionArn": "arn:aws:lambda:us-east-2:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KinesisBatchInfo": { 
        "shardId": "shardId-000000000001", 
        "startSequenceNumber": 
 "49601189658422359378836298521827638475320189012309704722", 
        "endSequenceNumber": 
 "49601189658422359378836298522902373528957594348623495186", 
        "approximateArrivalOfFirstRecord": "2019-11-14T00:38:04.835Z", 
        "approximateArrivalOfLastRecord": "2019-11-14T00:38:05.580Z", 
        "batchSize": 500, 
        "streamArn": "arn:aws:kinesis:us-east-2:123456789012:stream/mystream" 
    }
}
You can use this information to retrieve the aﬀected records from the stream for troubleshooting. 
The actual records aren't included, so you must process this record and retrieve them from the 
stream before they expire and are lost.
Error handling
1414

AWS Lambda
Developer Guide
Example Amazon S3 invocation record
The following example shows what Lambda sends to an Amazon S3 bucket for a failed Kinesis 
event source invocation. In addition to all of the ﬁelds from the previous example for SQS and SNS 
destinations, the payload ﬁeld contains the original invocation record as an escaped JSON string.
{ 
    "requestContext": { 
        "requestId": "c9b8fa9f-5a7f-xmpl-af9c-0c604cde93a5", 
        "functionArn": "arn:aws:lambda:us-east-2:123456789012:function:myfunction", 
        "condition": "RetryAttemptsExhausted", 
        "approximateInvokeCount": 1 
    }, 
    "responseContext": { 
        "statusCode": 200, 
        "executedVersion": "$LATEST", 
        "functionError": "Unhandled" 
    }, 
    "version": "1.0", 
    "timestamp": "2019-11-14T00:38:06.021Z", 
    "KinesisBatchInfo": { 
        "shardId": "shardId-000000000001", 
        "startSequenceNumber": 
 "49601189658422359378836298521827638475320189012309704722", 
        "endSequenceNumber": 
 "49601189658422359378836298522902373528957594348623495186", 
        "approximateArrivalOfFirstRecord": "2019-11-14T00:38:04.835Z", 
        "approximateArrivalOfLastRecord": "2019-11-14T00:38:05.580Z", 
        "batchSize": 500, 
        "streamArn": "arn:aws:kinesis:us-east-2:123456789012:stream/mystream" 
    }, 
    "payload": "<Whole Event>" // Only available in S3
}
The S3 object containing the invocation record uses the following naming convention:
aws/lambda/<ESM-UUID>/<shardID>/YYYY/MM/DD/YYYY-MM-DDTHH.MM.SS-<Random UUID>
Implementing stateful Kinesis Data Streams processing in Lambda
Lambda functions can run continuous stream processing applications. A stream represents 
unbounded data that ﬂows continuously through your application. To analyze information from 
Stateful processing
1415

AWS Lambda
Developer Guide
this continuously updating input, you can bound the included records using a window deﬁned in 
terms of time.
Tumbling windows are distinct time windows that open and close at regular intervals. By default, 
Lambda invocations are stateless—you cannot use them for processing data across multiple 
continuous invocations without an external database. However, with tumbling windows, you can 
maintain your state across invocations. This state contains the aggregate result of the messages 
previously processed for the current window. Your state can be a maximum of 1 MB per shard. If it 
exceeds that size, Lambda terminates the window early.
Each record in a stream belongs to a speciﬁc window. Lambda will process each record at least 
once, but doesn't guarantee that each record will be processed only once. In rare cases, such as 
error handling, some records might be processed more than once. Records are always processed in 
order the ﬁrst time. If records are processed more than once, they might be processed out of order.
Aggregation and processing
Your user managed function is invoked both for aggregation and for processing the ﬁnal results 
of that aggregation. Lambda aggregates all records received in the window. You can receive these 
records in multiple batches, each as a separate invocation. Each invocation receives a state. Thus, 
when using tumbling windows, your Lambda function response must contain a state property. 
If the response does not contain a state property, Lambda considers this a failed invocation. To 
satisfy this condition, your function can return a TimeWindowEventResponse object, which has 
the following JSON shape:
Example TimeWindowEventResponse values
{ 
    "state": { 
        "1": 282, 
        "2": 715 
    }, 
    "batchItemFailures": []
}
Note
For Java functions, we recommend using a Map<String, String> to represent the state.
Stateful processing
1416

AWS Lambda
Developer Guide
At the end of the window, the ﬂag isFinalInvokeForWindow is set to true to indicate that this 
is the ﬁnal state and that it’s ready for processing. After processing, the window completes and 
your ﬁnal invocation completes, and then the state is dropped.
At the end of your window, Lambda uses ﬁnal processing for actions on the aggregation results. 
Your ﬁnal processing is synchronously invoked. After successful invocation, your function 
checkpoints the sequence number and stream processing continues. If invocation is unsuccessful, 
your Lambda function suspends further processing until a successful invocation.
Example KinesisTimeWindowEvent
{ 
    "Records": [ 
        { 
            "kinesis": { 
                "kinesisSchemaVersion": "1.0", 
                "partitionKey": "1", 
                "sequenceNumber": 
 "49590338271490256608559692538361571095921575989136588898", 
                "data": "SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
                "approximateArrivalTimestamp": 1607497475.000 
            }, 
            "eventSource": "aws:kinesis", 
            "eventVersion": "1.0", 
            "eventID": 
 "shardId-000000000006:49590338271490256608559692538361571095921575989136588898", 
            "eventName": "aws:kinesis:record", 
            "invokeIdentityArn": "arn:aws:iam::123456789012:role/lambda-kinesis-role", 
            "awsRegion": "us-east-1", 
            "eventSourceARN": "arn:aws:kinesis:us-east-1:123456789012:stream/lambda-
stream" 
        } 
    ], 
    "window": { 
        "start": "2020-12-09T07:04:00Z", 
        "end": "2020-12-09T07:06:00Z" 
    }, 
    "state": { 
        "1": 282, 
        "2": 715 
    }, 
    "shardId": "shardId-000000000006", 
Stateful processing
1417

AWS Lambda
Developer Guide
    "eventSourceARN": "arn:aws:kinesis:us-east-1:123456789012:stream/lambda-stream", 
    "isFinalInvokeForWindow": false, 
    "isWindowTerminatedEarly": false
}
Conﬁguration
You can conﬁgure tumbling windows when you create or update an event source mapping. To 
conﬁgure a tumbling window, specify the window in seconds (TumblingWindowInSeconds). The 
following example AWS Command Line Interface (AWS CLI) command creates a streaming event 
source mapping that has a tumbling window of 120 seconds. The Lambda function deﬁned for 
aggregation and processing is named tumbling-window-example-function.
aws lambda create-event-source-mapping \
--event-source-arn arn:aws:kinesis:us-east-1:123456789012:stream/lambda-stream \
--function-name tumbling-window-example-function \
--starting-position TRIM_HORIZON \
--tumbling-window-in-seconds 120
Lambda determines tumbling window boundaries based on the time when records were inserted 
into the stream. All records have an approximate timestamp available that Lambda uses in 
boundary determinations.
Tumbling window aggregations do not support resharding. When a shard ends, Lambda considers 
the current window to be closed, and any child shards will start their own window in a fresh state. 
When no new records are being added to the current window, Lambda waits for up to 2 minutes 
before assuming that the window is over. This helps ensure that the function reads all records in 
the current window, even if the records are added intermittently.
Tumbling windows fully support the existing retry policies maxRetryAttempts and
maxRecordAge.
Example Handler.py – Aggregation and processing
The following Python function demonstrates how to aggregate and then process your ﬁnal state:
def lambda_handler(event, context): 
    print('Incoming event: ', event) 
    print('Incoming state: ', event['state'])
Stateful processing
1418

AWS Lambda
Developer Guide
#Check if this is the end of the window to either aggregate or process. 
    if event['isFinalInvokeForWindow']: 
        # logic to handle final state of the window 
        print('Destination invoke') 
    else: 
        print('Aggregate invoke')
#Check for early terminations 
    if event['isWindowTerminatedEarly']: 
        print('Window terminated early') 
    #Aggregation logic 
    state = event['state'] 
    for record in event['Records']: 
        state[record['kinesis']['partitionKey']] = state.get(record['kinesis']
['partitionKey'], 0) + 1 
    print('Returning state: ', state) 
    return {'state': state}
Lambda parameters for Amazon Kinesis Data Streams event source 
mappings
All Lambda event source mappings share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
Kinesis.
Parameter
Required
Default
Notes
BatchSize
N
100
Maximum: 10,000
BisectBatchOnFunct 
ionError
N
false
none
DestinationConﬁg
N
N/A
Amazon SQS queue 
or Amazon SNS 
topic destination for 
discarded records. 
For more informati 
on, see Conﬁguring 
Parameters
1419

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
destinations for failed 
invocations.
Enabled
N
true
none
EventSourceArn
Y
N/A
ARN of the data 
stream or a stream 
consumer
FunctionName
Y
N/A
none
FunctionResponseTy 
pes
N
N/A
To let your function 
report speciﬁc 
failures in a batch, 
include the value
ReportBat 
chItemFailures
in FunctionR 
esponseTypes
. 
For more informati 
on, see Conﬁguri 
ng partial batch 
response with Kinesis 
Data Streams and 
Lambda.
MaximumBa 
tchingWindowInSeco 
nds
N
0
none
Parameters
1420

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
MaximumRe 
cordAgeInSeconds
N
-1
-1 means inﬁnite: 
Lambda doesn't 
discard records 
(Kinesis Data Streams 
data retention 
settings still apply)
Minimum: -1
Maximum: 604,800
MaximumRe 
tryAttempts
N
-1
-1 means inﬁnite: 
failed records are 
retried until the 
record expires
Minimum: -1
Maximum: 10,000
ParallelizationFactor
N
1
Maximum: 10
StartingPosition
Y
N/A
AT_TIMESTAMP, 
TRIM_HORIZON, or 
LATEST
StartingPositionTi 
mestamp
N
N/A
Only valid if 
StartingPosition is set 
to AT_TIMESTAMP. 
The time from which 
to start reading, in 
Unix time seconds
TumblingWindowInSe 
conds
N
N/A
Minimum: 0
Maximum: 900
Parameters
1421

AWS Lambda
Developer Guide
Using event ﬁltering with a Kinesis event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for Kinesis event sources.
Note
Kinesis event source mappings only support ﬁltering on the data key.
Topics
• Kinesis event ﬁltering basics
• Filtering Kinesis aggregated records
Kinesis event ﬁltering basics
Suppose a producer is putting JSON formatted data into your Kinesis data stream. An example 
record would look like the following, with the JSON data converted to a Base64 encoded string in 
the data ﬁeld.
{ 
    "kinesis": { 
        "kinesisSchemaVersion": "1.0", 
        "partitionKey": "1", 
        "sequenceNumber": "49590338271490256608559692538361571095921575989136588898", 
        "data": 
 "eyJSZWNvcmROdW1iZXIiOiAiMDAwMSIsICJUaW1lU3RhbXAiOiAieXl5eS1tbS1kZFRoaDptbTpzcyIsICJSZXF1ZXN0Q
        "approximateArrivalTimestamp": 1545084650.987 
        }, 
    "eventSource": "aws:kinesis", 
    "eventVersion": "1.0", 
    "eventID": 
 "shardId-000000000006:49590338271490256608559692538361571095921575989136588898", 
    "eventName": "aws:kinesis:record", 
    "invokeIdentityArn": "arn:aws:iam::123456789012:role/lambda-role", 
    "awsRegion": "us-east-2", 
Event ﬁltering
1422

AWS Lambda
Developer Guide
    "eventSourceARN": "arn:aws:kinesis:us-east-2:123456789012:stream/lambda-stream"
}
As long as the data the producer puts into the stream is valid JSON, you can use event ﬁltering to 
ﬁlter records using the data key. Suppose a producer is putting records into your Kinesis stream in 
the following JSON format.
{ 
    "record": 12345, 
    "order": { 
        "type": "buy", 
        "stock": "ANYCO", 
        "quantity": 1000 
        }
}
To ﬁlter only those records where the order type is “buy,” the FilterCriteria object would be as 
follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"data\" : { \"order\" : { \"type\" : [ \"buy\" ] } } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "data": { 
        "order": { 
            "type": [ "buy" ] 
            } 
      }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Event ﬁltering
1423

AWS Lambda
Developer Guide
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "data" : { "order" : { "type" : [ "buy" ] } } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:kinesis:us-east-2:123456789012:stream/my-stream \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : { \"order\" : { \"type
\" : [ \"buy\" ] } } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : { \"order\" : { \"type
\" : [ \"buy\" ] } } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "data" : { "order" : { "type" : [ "buy" ] } } }'
To properly ﬁlter events from Kinesis sources, both the data ﬁeld and your ﬁlter criteria for the 
data ﬁeld must be in valid JSON format. If either ﬁeld isn't in a valid JSON format, Lambda drops 
the message or throws an exception. The following table summarizes the speciﬁc behavior:
Event ﬁltering
1424

AWS Lambda
Developer Guide
Incoming data format
Filter pattern format for 
data properties
Resulting action
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Non-JSON
Lambda throws an exception 
at the time of the event 
source mapping creation or 
update. The ﬁlter pattern for 
data properties must be in a 
valid JSON format.
Non-JSON
Valid JSON
Lambda drops the record.
Non-JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Non-JSON
Non-JSON
Lambda throws an exception 
at the time of the event 
source mapping creation or 
update. The ﬁlter pattern for 
data properties must be in a 
valid JSON format.
Filtering Kinesis aggregated records
With Kinesis, you can aggregate multiple records into a single Kinesis Data Streams record to 
increase your data throughput. Lambda can only apply ﬁlter criteria to aggregated records 
when you use Kinesis enhanced fan-out. Filtering aggregated records with standard Kinesis isn't 
supported. When using enhanced fan-out, you conﬁgure a Kinesis dedicated-throughput consumer 
Event ﬁltering
1425

AWS Lambda
Developer Guide
to act as the trigger for your Lambda function. Lambda then ﬁlters the aggregated records and 
passes only those records that meet your ﬁlter criteria.
To learn more about Kinesis record aggregation, refer to the Aggregation section on the Kinesis 
Producer Library (KPL) Key Concepts page. To Learn more about using Lambda with Kinesis 
enhanced fan-out, see Increasing real-time stream processing performance with Amazon Kinesis 
Data Streams enhanced fan-out and AWS Lambda on the AWS compute blog.
Tutorial: Using Lambda with Kinesis Data Streams
In this tutorial, you create a Lambda function to consume events from a Amazon Kinesis data 
stream.
1. Custom app writes records to the stream.
2. AWS Lambda polls the stream and, when it detects new records in the stream, invokes your 
Lambda function.
3. AWS Lambda runs the Lambda function by assuming the execution role you speciﬁed at the time 
you created the Lambda function.
Prerequisites
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Create the execution role
Create the execution role that gives your function permission to access AWS resources.
Tutorial
1426

AWS Lambda
Developer Guide
To create an execution role
1.
Open the roles page in the IAM console.
2.
Choose Create role.
3.
Create a role with the following properties.
• Trusted entity – AWS Lambda.
• Permissions – AWSLambdaKinesisExecutionRole.
• Role name – lambda-kinesis-role.
The AWSLambdaKinesisExecutionRole policy has the permissions that the function needs to read 
items from Kinesis and write logs to CloudWatch Logs.
Create the function
Create a Lambda function that processes your Kinesis messages. The function code logs the event 
ID and event data of the Kinesis record to CloudWatch Logs.
This tutorial uses the Node.js 18.x runtime, but we've also provided example code in other runtime 
languages. You can select the tab in the following box to see code for the runtime you're interested 
in. The JavaScript code you'll use in this step is in the ﬁrst example shown in the JavaScript tab.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a Kinesis event with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0 
using System.Text;
using Amazon.Lambda.Core;
using Amazon.Lambda.KinesisEvents;
using AWS.Lambda.Powertools.Logging;
Tutorial
1427

AWS Lambda
Developer Guide
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace KinesisIntegrationSampleCode;
public class Function
{ 
    // Powertools Logger requires an environment variables against your function 
    // POWERTOOLS_SERVICE_NAME 
    [Logging(LogEvent = true)] 
    public async Task FunctionHandler(KinesisEvent evnt, ILambdaContext context) 
    { 
        if (evnt.Records.Count == 0) 
        { 
            Logger.LogInformation("Empty Kinesis Event received"); 
            return; 
        } 
        foreach (var record in evnt.Records) 
        { 
            try 
            { 
                Logger.LogInformation($"Processed Event with EventId: 
 {record.EventId}"); 
                string data = await GetRecordDataAsync(record.Kinesis, context); 
                Logger.LogInformation($"Data: {data}"); 
                // TODO: Do interesting work based on the new data 
            } 
            catch (Exception ex) 
            { 
                Logger.LogError($"An error occurred {ex.Message}"); 
                throw; 
            } 
        } 
        Logger.LogInformation($"Successfully processed {evnt.Records.Count} 
 records."); 
    } 
    private async Task<string> GetRecordDataAsync(KinesisEvent.Record record, 
 ILambdaContext context) 
    { 
Tutorial
1428

AWS Lambda
Developer Guide
        byte[] bytes = record.Data.ToArray(); 
        string data = Encoding.UTF8.GetString(bytes); 
        await Task.CompletedTask; //Placeholder for actual async work 
        return data; 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a Kinesis event with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "log" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(ctx context.Context, kinesisEvent events.KinesisEvent) error { 
 if len(kinesisEvent.Records) == 0 { 
  log.Printf("empty Kinesis event received") 
  return nil 
 } 
 for _, record := range kinesisEvent.Records { 
  log.Printf("processed Kinesis event with EventId: %v", record.EventID) 
  recordDataBytes := record.Kinesis.Data 
  recordDataText := string(recordDataBytes) 
  log.Printf("record data: %v", recordDataText) 
Tutorial
1429

AWS Lambda
Developer Guide
  // TODO: Do interesting work based on the new data 
 } 
 log.Printf("successfully processed %v records", len(kinesisEvent.Records)) 
 return nil
}
func main() { 
 lambda.Start(handler)
}
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a Kinesis event with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package example;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.LambdaLogger;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.KinesisEvent;
public class Handler implements RequestHandler<KinesisEvent, Void> { 
    @Override 
    public Void handleRequest(final KinesisEvent event, final Context context) { 
        LambdaLogger logger = context.getLogger(); 
        if (event.getRecords().isEmpty()) { 
            logger.log("Empty Kinesis Event received"); 
            return null; 
        } 
        for (KinesisEvent.KinesisEventRecord record : event.getRecords()) { 
            try { 
Tutorial
1430

AWS Lambda
Developer Guide
                logger.log("Processed Event with EventId: "+record.getEventID()); 
                String data = new String(record.getKinesis().getData().array()); 
                logger.log("Data:"+ data); 
                // TODO: Do interesting work based on the new data 
            } 
            catch (Exception ex) { 
                logger.log("An error occurred:"+ex.getMessage()); 
                throw ex; 
            } 
        } 
        logger.log("Successfully processed:"+event.getRecords().size()+" 
 records"); 
        return null; 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a Kinesis event with Lambda using JavaScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
exports.handler = async (event, context) => { 
  for (const record of event.Records) { 
    try { 
      console.log(`Processed Kinesis Event - EventID: ${record.eventID}`); 
      const recordData = await getRecordDataAsync(record.kinesis); 
      console.log(`Record Data: ${recordData}`); 
      // TODO: Do interesting work based on the new data 
    } catch (err) { 
      console.error(`An error occurred ${err}`); 
      throw err; 
Tutorial
1431

AWS Lambda
Developer Guide
    } 
  } 
  console.log(`Successfully processed ${event.Records.length} records.`);
};
async function getRecordDataAsync(payload) { 
  var data = Buffer.from(payload.data, "base64").toString("utf-8"); 
  await Promise.resolve(1); //Placeholder for actual async work 
  return data;
}
Consuming a Kinesis event with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { 
  KinesisStreamEvent, 
  Context, 
  KinesisStreamHandler, 
  KinesisStreamRecordPayload,
} from "aws-lambda";
import { Buffer } from "buffer";
import { Logger } from "@aws-lambda-powertools/logger";
const logger = new Logger({ 
  logLevel: "INFO", 
  serviceName: "kinesis-stream-handler-sample",
});
export const functionHandler: KinesisStreamHandler = async ( 
  event: KinesisStreamEvent, 
  context: Context
): Promise<void> => { 
  for (const record of event.Records) { 
    try { 
      logger.info(`Processed Kinesis Event - EventID: ${record.eventID}`); 
      const recordData = await getRecordDataAsync(record.kinesis); 
      logger.info(`Record Data: ${recordData}`); 
      // TODO: Do interesting work based on the new data 
    } catch (err) { 
      logger.error(`An error occurred ${err}`); 
      throw err; 
Tutorial
1432

AWS Lambda
Developer Guide
    } 
    logger.info(`Successfully processed ${event.Records.length} records.`); 
  }
};
async function getRecordDataAsync( 
  payload: KinesisStreamRecordPayload
): Promise<string> { 
  var data = Buffer.from(payload.data, "base64").toString("utf-8"); 
  await Promise.resolve(1); //Placeholder for actual async work 
  return data;
}
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Kinesis event with Lambda using PHP.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
<?php
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\Kinesis\KinesisEvent;
use Bref\Event\Kinesis\KinesisHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler extends KinesisHandler
{ 
    private StderrLogger $logger; 
Tutorial
1433

AWS Lambda
Developer Guide
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
    public function handleKinesis(KinesisEvent $event, Context $context): void 
    { 
        $this->logger->info("Processing records"); 
        $records = $event->getRecords(); 
        foreach ($records as $record) { 
            $data = $record->getData(); 
            $this->logger->info(json_encode($data)); 
            // TODO: Do interesting work based on the new data 
            // Any exception thrown will be logged and the invocation will be 
 marked as failed 
        } 
        $totalRecords = count($records); 
        $this->logger->info("Successfully processed $totalRecords records"); 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming a Kinesis event with Lambda using Python.
Tutorial
1434

AWS Lambda
Developer Guide
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
import base64
def lambda_handler(event, context): 
    for record in event['Records']: 
        try: 
            print(f"Processed Kinesis Event - EventID: {record['eventID']}") 
            record_data = base64.b64decode(record['kinesis']
['data']).decode('utf-8') 
            print(f"Record Data: {record_data}") 
            # TODO: Do interesting work based on the new data 
        except Exception as e: 
            print(f"An error occurred {e}") 
            raise e 
    print(f"Successfully processed {len(event['Records'])} records.")
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Kinesis event with Lambda using Ruby.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
require 'aws-sdk'
def lambda_handler(event:, context:) 
  event['Records'].each do |record| 
    begin 
      puts "Processed Kinesis Event - EventID: #{record['eventID']}" 
      record_data = get_record_data_async(record['kinesis']) 
      puts "Record Data: #{record_data}" 
      # TODO: Do interesting work based on the new data 
Tutorial
1435

AWS Lambda
Developer Guide
    rescue => err 
      $stderr.puts "An error occurred #{err}" 
      raise err 
    end 
  end 
  puts "Successfully processed #{event['Records'].length} records."
end
def get_record_data_async(payload) 
  data = Base64.decode64(payload['data']).force_encoding('UTF-8') 
  # Placeholder for actual async work 
  # You can use Ruby's asynchronous programming tools like async/await or fibers 
 here. 
  return data
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an Kinesis event with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::event::kinesis::KinesisEvent;
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
async fn function_handler(event: LambdaEvent<KinesisEvent>) -> Result<(), Error> 
 { 
    if event.payload.records.is_empty() { 
        tracing::info!("No records found. Exiting."); 
        return Ok(()); 
    } 
    event.payload.records.iter().for_each(|record| { 
Tutorial
1436

AWS Lambda
Developer Guide
        tracing::info!("EventId: 
 {}",record.event_id.as_deref().unwrap_or_default()); 
        let record_data = std::str::from_utf8(&record.kinesis.data); 
        match record_data { 
            Ok(data) => { 
                // log the record data 
                tracing::info!("Data: {}", data); 
            } 
            Err(e) => { 
                tracing::error!("Error: {}", e); 
            } 
        } 
    }); 
    tracing::info!( 
        "Successfully processed {} records", 
        event.payload.records.len() 
    ); 
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        // disable printing the name of the module in every log line. 
        .with_target(false) 
        // disabling time is handy because CloudWatch will add the ingestion 
 time. 
        .without_time() 
        .init(); 
    run(service_fn(function_handler)).await
}
To create the function
1.
Create a directory for the project, and then switch to that directory.
Tutorial
1437

AWS Lambda
Developer Guide
mkdir kinesis-tutorial
cd kinesis-tutorial
2.
Copy the sample JavaScript code into a new ﬁle named index.js.
3.
Create a deployment package.
zip function.zip index.js
4.
Create a Lambda function with the create-function command.
aws lambda create-function --function-name ProcessKinesisRecords \
--zip-file fileb://function.zip --handler index.handler --runtime nodejs18.x \
--role arn:aws:iam::111122223333:role/lambda-kinesis-role
Test the Lambda function
Invoke your Lambda function manually using the invoke AWS Lambda CLI command and a 
sample Kinesis event.
To test the Lambda function
1.
Copy the following JSON into a ﬁle and save it as input.txt.
{ 
    "Records": [ 
        { 
            "kinesis": { 
                "kinesisSchemaVersion": "1.0", 
                "partitionKey": "1", 
                "sequenceNumber": 
 "49590338271490256608559692538361571095921575989136588898", 
                "data": "SGVsbG8sIHRoaXMgaXMgYSB0ZXN0Lg==", 
                "approximateArrivalTimestamp": 1545084650.987 
            }, 
            "eventSource": "aws:kinesis", 
            "eventVersion": "1.0", 
            "eventID": 
 "shardId-000000000006:49590338271490256608559692538361571095921575989136588898", 
            "eventName": "aws:kinesis:record", 
Tutorial
1438

AWS Lambda
Developer Guide
            "invokeIdentityArn": "arn:aws:iam::111122223333:role/lambda-kinesis-
role", 
            "awsRegion": "us-east-2", 
            "eventSourceARN": "arn:aws:kinesis:us-east-2:111122223333:stream/
lambda-stream" 
        } 
    ]
}
2.
Use the invoke command to send the event to the function.
aws lambda invoke --function-name ProcessKinesisRecords \
--cli-binary-format raw-in-base64-out \
--payload file://input.txt outputfile.txt
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the 
default setting, run aws configure set cli-binary-format raw-in-base64-out. For 
more information, see AWS CLI supported global command line options in the AWS Command 
Line Interface User Guide for Version 2.
The response is saved to out.txt.
Create a Kinesis stream
Use the create-stream  command to create a stream.
aws kinesis create-stream --stream-name lambda-stream --shard-count 1
Run the following describe-stream command to get the stream ARN.
aws kinesis describe-stream --stream-name lambda-stream
You should see the following output:
{ 
    "StreamDescription": { 
        "Shards": [ 
            { 
                "ShardId": "shardId-000000000000", 
                "HashKeyRange": { 
Tutorial
1439

AWS Lambda
Developer Guide
                    "StartingHashKey": "0", 
                    "EndingHashKey": "340282366920746074317682119384634633455" 
                }, 
                "SequenceNumberRange": { 
                    "StartingSequenceNumber": 
 "49591073947768692513481539594623130411957558361251844610" 
                } 
            } 
        ], 
        "StreamARN": "arn:aws:kinesis:us-east-1:111122223333:stream/lambda-stream", 
        "StreamName": "lambda-stream", 
        "StreamStatus": "ACTIVE", 
        "RetentionPeriodHours": 24, 
        "EnhancedMonitoring": [ 
            { 
                "ShardLevelMetrics": [] 
            } 
        ], 
        "EncryptionType": "NONE", 
        "KeyId": null, 
        "StreamCreationTimestamp": 1544828156.0 
    }
}
You use the stream ARN in the next step to associate the stream with your Lambda function.
Add an event source in AWS Lambda
Run the following AWS CLI add-event-source command.
aws lambda create-event-source-mapping --function-name ProcessKinesisRecords \
--event-source  arn:aws:kinesis:us-east-1:111122223333:stream/lambda-stream \
--batch-size 100 --starting-position LATEST
Note the mapping ID for later use. You can get a list of event source mappings by running the
list-event-source-mappings command.
aws lambda list-event-source-mappings --function-name ProcessKinesisRecords \
--event-source arn:aws:kinesis:us-east-1:111122223333:stream/lambda-stream
In the response, you can verify the status value is enabled. Event source mappings can be disabled 
to pause polling temporarily without losing any records.
Tutorial
1440

AWS Lambda
Developer Guide
Test the setup
To test the event source mapping, add event records to your Kinesis stream. The --data value is a 
string that the CLI encodes to base64 prior to sending it to Kinesis. You can run the same command 
more than once to add multiple records to the stream.
aws kinesis put-record --stream-name lambda-stream --partition-key 1 \
--data "Hello, this is a test."
Lambda uses the execution role to read records from the stream. Then it invokes your Lambda 
function, passing in batches of records. The function decodes data from each record and logs it, 
sending the output to CloudWatch Logs. View the logs in the CloudWatch console.
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the Kinesis stream
1.
Sign in to the AWS Management Console and open the Kinesis console at https:// 
console.aws.amazon.com/kinesis.
Tutorial
1441

AWS Lambda
Developer Guide
2.
Select the stream you created.
3.
Choose Actions, Delete.
4.
Enter delete in the text input ﬁeld.
5.
Choose Delete.
Tutorial
1442

AWS Lambda
Developer Guide
Using Lambda with Kubernetes
You can deploy and manage Lambda functions with the Kubernetes API using AWS Controllers for 
Kubernetes (ACK) or Crossplane.
AWS Controllers for Kubernetes (ACK)
You can use ACK to deploy and manage AWS resources from the Kubernetes API. Through ACK, 
AWS provides open-source custom controllers for AWS services such as Lambda, Amazon Elastic 
Container Registry (Amazon ECR), Amazon Simple Storage Service (Amazon S3), and Amazon 
SageMaker AI. Each supported AWS service has its own custom controller. In your Kubernetes 
cluster, install a controller for each AWS service that you want to use. Then, create a Custom 
Resource Deﬁnition (CRD) to deﬁne the AWS resources.
We recommend that you use Helm 3.8 or later to install ACK controllers. Every ACK controller 
comes with its own Helm chart, which installs the controller, CRDs, and Kubernetes RBAC rules. For 
more information, see Install an ACK Controller in the ACK documentation.
After you create the ACK custom resource, you can use it like any other built-in Kubernetes object. 
For example, you can deploy and manage Lambda functions with your preferred Kubernetes 
toolchains, including kubectl.
Here are some example use cases for provisioning Lambda functions through ACK:
• Your organization uses role-based access control (RBAC) and IAM roles for service accounts to 
create permissions boundaries. With ACK, you can reuse this security model for Lambda without 
having to create new users and policies.
• Your organization has a DevOps process to deploy resources into an Amazon Elastic Kubernetes 
Service (Amazon EKS) cluster using Kubernetes manifests. With ACK, you can use a manifest to 
provision Lambda functions without creating separate infrastructure as code templates.
For more information about using ACK, see the Lambda tutorial in the ACK documentation.
Crossplane
Crossplane is an open-source Cloud Native Computing Foundation (CNCF) project that uses 
Kubernetes to manage cloud infrastructure resources. With Crossplane, developers can request 
infrastructure without needing to understand its complexities. Platform teams retain control over 
how the infrastructure is provisioned and managed.
Kubernetes
1443

AWS Lambda
Developer Guide
Using Crossplane, you can deploy and manage Lambda functions with your preferred Kubernetes 
toolchains such as kubectl, and any CI/CD pipeline that can deploy manifests to Kubernetes. Here 
are some example use cases for provisioning Lambda functions through Crossplane:
• Your organization wants to enforce compliance by ensuring that Lambda functions have the 
correct tags. Platform teams can use Crossplane Compositions to deﬁne this policy through API 
abstractions. Developers can then use these abstractions to deploy Lambda functions with tags.
• Your project uses GitOps with Kubernetes. In this model, Kubernetes continuously reconciles 
the git repository (desired state) with the resources running inside the cluster (current state). If 
there are diﬀerences, the GitOps process automatically makes changes to the cluster. You can 
use GitOps with Kubernetes for deploying and managing Lambda functions through Crossplane, 
using familiar Kubernetes tools and concepts such as CRDs and Controllers.
To learn more about using Crossplane with Lambda, see the following:
• AWS Blueprints for Crossplane: This repository includes examples of how to use Crossplane to 
deploy AWS resources, including Lambda functions.
Note
AWS Blueprints for Crossplane are under active development and should not be used in 
production.
• Deploying Lambda with Amazon EKS and Crossplane: This video demonstrates an advanced 
example of deploying an AWS serverless architecture with Crossplane, exploring the design from 
both the developer and platform perspectives.
Crossplane
1444

AWS Lambda
Developer Guide
Using Lambda with Amazon MQ
Note
If you want to send data to a target other than a Lambda function or enrich the data before 
sending it, see  Amazon EventBridge Pipes.
Amazon MQ is a managed message broker service for Apache ActiveMQ and RabbitMQ. A message 
broker enables software applications and components to communicate using various programming 
languages, operating systems, and formal messaging protocols through either topic or queue event 
destinations.
Amazon MQ can also manage Amazon Elastic Compute Cloud (Amazon EC2) instances on your 
behalf by installing ActiveMQ or RabbitMQ brokers and by providing diﬀerent network topologies 
and other infrastructure needs.
You can use a Lambda function to process records from your Amazon MQ message broker. Lambda 
invokes your function through an event source mapping, a Lambda resource that reads messages 
from your broker and invokes the function synchronously.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
The Amazon MQ event source mapping has the following conﬁguration restrictions:
• Concurrency – Lambda functions that use an Amazon MQ event source mapping have a 
default maximum concurrency setting. For ActiveMQ, the Lambda service limits the number 
of concurrent execution environments to ﬁve per Amazon MQ event source mapping. For 
RabbitMQ, the number of concurrent execution environments is limited to 1 per Amazon MQ 
event source mapping. Even if you change your function's reserved or provisioned concurrency 
settings, the Lambda service won't make more execution environments available. To request an 
increase in the default maximum concurrency for a single Amazon MQ event source mapping, 
MQ
1445

AWS Lambda
Developer Guide
contact Support with the event source mapping UUID, as well as the region. Because increases 
are applied at the speciﬁc event source mapping level, not the account or region level, you need 
to manually request a scaling increase for each event source mapping.
• Cross account – Lambda does not support cross-account processing. You cannot use Lambda to 
process records from an Amazon MQ message broker that is in a diﬀerent AWS account.
• Authentication – For ActiveMQ, only the ActiveMQ SimpleAuthenticationPlugin is supported. For 
RabbitMQ, only the PLAIN authentication mechanism is supported. Users must use AWS Secrets 
Manager to manage their credentials. For more information about ActiveMQ authentication, see
Integrating ActiveMQ brokers with LDAP in the Amazon MQ Developer Guide.
• Connection quota – Brokers have a maximum number of allowed connections per wire-level 
protocol. This quota is based on the broker instance type. For more information, see the Brokers
section of Quotas in Amazon MQ in the Amazon MQ Developer Guide.
• Connectivity – You can create brokers in a public or private virtual private cloud (VPC). For 
private VPCs, your Lambda function needs access to the VPC to receive messages. For more 
information, see the section called “Conﬁgure network security” later in this section.
• Event destinations – Only queue destinations are supported. However, you can use a virtual 
topic, which behaves as a topic internally while interacting with Lambda as a queue. For more 
information, see Virtual Destinations on the Apache ActiveMQ website, and Virtual Hosts on the 
RabbitMQ website.
• Network topology – For ActiveMQ, only one single-instance or standby broker is supported per 
event source mapping. For RabbitMQ, only one single-instance broker or cluster deployment is 
supported per event source mapping. Single-instance brokers require a failover endpoint. For 
more information about these broker deployment modes, see Active MQ Broker Architecture and
Rabbit MQ Broker Architecturein the Amazon MQ Developer Guide.
• Protocols – Supported protocols depend on the type of Amazon MQ integration.
• For ActiveMQ integrations, Lambda consumes messages using the OpenWire/Java Message 
Service (JMS) protocol. No other protocols are supported for consuming messages. Within the 
JMS protocol, only TextMessage and BytesMessage are supported. Lambda also supports 
JMS custom properties. For more information about the OpenWire protocol, see OpenWire on 
the Apache ActiveMQ website.
• For RabbitMQ integrations, Lambda consumes messages using the AMQP 0-9-1 protocol. 
No other protocols are supported for consuming messages. For more information about 
RabbitMQ's implementation of the AMQP 0-9-1 protocol, see AMQP 0-9-1 Complete 
Reference Guide on the RabbitMQ website.
MQ
1446

AWS Lambda
Developer Guide
Lambda automatically supports the latest versions of ActiveMQ and RabbitMQ that Amazon MQ 
supports. For the latest supported versions, see Amazon MQ release notes in the Amazon MQ 
Developer Guide.
Note
By default, Amazon MQ has a weekly maintenance window for brokers. During that window 
of time, brokers are unavailable. For brokers without standby, Lambda cannot process any 
messages during that window.
Topics
• Understanding the Lambda consumer group for Amazon MQ
• Conﬁguring Amazon MQ event source for Lambda
• Event source mapping parameters
• Filter events from an Amazon MQ event source
• Troubleshoot Amazon MQ event source mapping errors
Understanding the Lambda consumer group for Amazon MQ
To interact with Amazon MQ, Lambda creates a consumer group which can read from your Amazon 
MQ brokers. The consumer group is created with the same ID as the event source mapping UUID.
For Amazon MQ event sources, Lambda batches records together and sends them to your function 
in a single payload. To control behavior, you can conﬁgure the batching window and batch size. 
Lambda pulls messages until it processes the payload size maximum of 6 MB, the batching window 
expires, or the number of records reaches the full batch size. For more information, see Batching 
behavior.
The consumer group retrieves the messages as a BLOB of bytes, base64-encodes them into a single 
JSON payload, and then invokes your function. If your function returns an error for any of the 
messages in a batch, Lambda retries the whole batch of messages until processing succeeds or the 
messages expire.
Understanding the Lambda consumer group for Amazon MQ
1447

AWS Lambda
Developer Guide
Note
While Lambda functions typically have a maximum timeout limit of 15 minutes, event 
source mappings for Amazon MSK, self-managed Apache Kafka, Amazon DocumentDB, and 
Amazon MQ for ActiveMQ and RabbitMQ only support functions with maximum timeout 
limits of 14 minutes. This constraint ensures that the event source mapping can properly 
handle function errors and retries.
You can monitor a given function's concurrency usage using the ConcurrentExecutions
metric in Amazon CloudWatch. For more information about concurrency, see the section called 
“Conﬁguring reserved concurrency”.
Example Amazon MQ record events
ActiveMQ
{ 
   "eventSource": "aws:mq", 
   "eventSourceArn": "arn:aws:mq:us-
east-2:111122223333:broker:test:b-9bcfa592-423a-4942-879d-eb284b418fc8", 
   "messages": [ 
      {  
        "messageID": "ID:b-9bcfa592-423a-4942-879d-eb284b418fc8-1.mq.us-
east-2.amazonaws.com-37557-1234520418293-4:1:1:1:1",  
        "messageType": "jms/text-message", 
        "deliveryMode": 1, 
        "replyTo": null, 
        "type": null, 
        "expiration": "60000", 
        "priority": 1, 
        "correlationId": "myJMSCoID", 
        "redelivered": false, 
        "destination": {  
          "physicalName": "testQueue"  
        }, 
        "data":"QUJDOkFBQUE=", 
        "timestamp": 1598827811958, 
        "brokerInTime": 1598827811958,  
        "brokerOutTime": 1598827811959,  
        "properties": { 
          "index": "1", 
Understanding the Lambda consumer group for Amazon MQ
1448

AWS Lambda
Developer Guide
          "doAlarm": "false", 
          "myCustomProperty": "value" 
        } 
      }, 
      {  
        "messageID": "ID:b-9bcfa592-423a-4942-879d-eb284b418fc8-1.mq.us-
east-2.amazonaws.com-37557-1234520418293-4:1:1:1:1", 
        "messageType": "jms/bytes-message", 
        "deliveryMode": 1, 
        "replyTo": null, 
        "type": null, 
        "expiration": "60000", 
        "priority": 2, 
        "correlationId": "myJMSCoID1", 
        "redelivered": false, 
        "destination": {  
          "physicalName": "testQueue"  
        }, 
        "data":"LQaGQ82S48k=", 
        "timestamp": 1598827811958, 
        "brokerInTime": 1598827811958,  
        "brokerOutTime": 1598827811959,  
        "properties": { 
          "index": "1", 
          "doAlarm": "false", 
          "myCustomProperty": "value" 
        } 
      } 
   ]
}
RabbitMQ
{ 
  "eventSource": "aws:rmq", 
  "eventSourceArn": "arn:aws:mq:us-
east-2:111122223333:broker:pizzaBroker:b-9bcfa592-423a-4942-879d-eb284b418fc8", 
  "rmqMessagesByQueue": { 
    "pizzaQueue::/": [ 
      { 
        "basicProperties": { 
          "contentType": "text/plain", 
Understanding the Lambda consumer group for Amazon MQ
1449

AWS Lambda
Developer Guide
          "contentEncoding": null, 
          "headers": { 
            "header1": { 
              "bytes": [ 
                118, 
                97, 
                108, 
                117, 
                101, 
                49 
              ] 
            }, 
            "header2": { 
              "bytes": [ 
                118, 
                97, 
                108, 
                117, 
                101, 
                50 
              ] 
            }, 
            "numberInHeader": 10 
          }, 
          "deliveryMode": 1, 
          "priority": 34, 
          "correlationId": null, 
          "replyTo": null, 
          "expiration": "60000", 
          "messageId": null, 
          "timestamp": "Jan 1, 1970, 12:33:41 AM", 
          "type": null, 
          "userId": "AIDACKCEVSQ6C2EXAMPLE", 
          "appId": null, 
          "clusterId": null, 
          "bodySize": 80 
        }, 
        "redelivered": false, 
        "data": "eyJ0aW1lb3V0IjowLCJkYXRhIjoiQ1pybWYwR3c4T3Y0YnFMUXhENEUifQ==" 
      } 
    ] 
  }
}
Understanding the Lambda consumer group for Amazon MQ
1450

AWS Lambda
Developer Guide
Note
In the RabbitMQ example, pizzaQueue is the name of the RabbitMQ queue, and / is the 
name of the virtual host. When receiving messages, the event source lists messages under
pizzaQueue::/.
Conﬁguring Amazon MQ event source for Lambda
Topics
• Conﬁgure network security
• Create the event source mapping
Conﬁgure network security
To give Lambda full access to Amazon MQ through your event source mapping, either your broker 
must use a public endpoint (public IP address), or you must provide access to the Amazon VPC you 
created the broker in.
When you use Amazon MQ with Lambda, create AWS PrivateLink VPC endpoints that provide your 
function access to the resources in your Amazon VPC.
Note
AWS PrivateLink VPC endpoints are required for functions with event source mappings that 
use the default (on-demand) mode for event pollers. If your event source mapping uses 
provisioned mode, you don't need to conﬁgure AWS PrivateLink VPC endpoints.
Create an endpoint to provide access to the following resources:
• Lambda — Create an endpoint for the Lambda service principal.
• AWS STS — Create an endpoint for the AWS STS in order for a service principal to assume a role 
on your behalf.
• Secrets Manager — If your broker uses Secrets Manager to store credentials, create an endpoint 
for Secrets Manager.
Conﬁgure event source
1451

AWS Lambda
Developer Guide
Alternatively, conﬁgure a NAT gateway on each public subnet in the Amazon VPC. For more 
information, see the section called “Internet access for VPC functions”.
When you create an event source mapping for Amazon MQ, Lambda checks whether Elastic 
Network Interfaces (ENIs) are already present for the subnets and security groups conﬁgured for 
your Amazon VPC. If Lambda ﬁnds existing ENIs, it attempts to re-use them. Otherwise, Lambda 
creates new ENIs to connect to the event source and invoke your function.
Note
Lambda functions always run inside VPCs owned by the Lambda service. Your function's 
VPC conﬁguration does not aﬀect the event source mapping. Only the networking 
conﬁguration of the event source's determines how Lambda connects to your event source.
Conﬁgure the security groups for the Amazon VPC containing your broker. By default, Amazon 
MQ uses the following ports: 61617 (Amazon MQ for ActiveMQ), and 5671 (Amazon MQ for 
RabbitMQ).
• Inbound rules – Allow all traﬃc on the default broker port for the security group associated 
with your event source. Alternatively, you can use a self-referencing security group rule to allow 
access from instances within the same security group.
• Outbound rules – Allow all traﬃc on port 443 for external destinations if your function needs to 
communicate with AWS services. Alternatively, you can also use a self-referencing security group 
rule to limit access to the broker if you don't need to communicate with other AWS services.
• Amazon VPC endpoint inbound rules — If you are using an Amazon VPC endpoint, the security 
group associated with your Amazon VPC endpoint must allow inbound traﬃc on port 443 from 
the broker security group.
If your broker uses authentication, you can also restrict the endpoint policy for the Secrets Manager 
endpoint. To call the Secrets Manager API, Lambda uses your function role, not the Lambda service 
principal.
Example VPC endpoint policy — Secrets Manager endpoint
{ 
      "Statement": [ 
          { 
Conﬁgure event source
1452

AWS Lambda
Developer Guide
              "Action": "secretsmanager:GetSecretValue", 
              "Effect": "Allow", 
              "Principal": { 
                  "AWS": [ 
                      "arn:aws::iam::123456789012:role/my-role" 
                  ] 
              }, 
              "Resource": "arn:aws::secretsmanager:us-west-2:123456789012:secret:my-
secret" 
          } 
      ] 
  }
When you use Amazon VPC endpoints, AWS routes your API calls to invoke your function using 
the endpoint's Elastic Network Interface (ENI). The Lambda service principal needs to call
lambda:InvokeFunction on any roles and functions that use those ENIs.
By default, Amazon VPC endpoints have open IAM policies that allow broad access to resources. 
Best practice is to restrict these policies to perform the needed actions using that endpoint. 
To ensure that your event source mapping is able to invoke your Lambda function, the VPC 
endpoint policy must allow the Lambda service principal to call sts:AssumeRole and
lambda:InvokeFunction. Restricting your VPC endpoint policies to allow only API calls 
originating within your organization prevents the event source mapping from functioning properly, 
so "Resource": "*" is required in these policies.
The following example VPC endpoint policies show how to grant the required access to the 
Lambda service principal for the AWS STS and Lambda endpoints.
Example VPC Endpoint policy — AWS STS endpoint
{ 
      "Statement": [ 
          { 
              "Action": "sts:AssumeRole", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
Conﬁgure event source
1453

AWS Lambda
Developer Guide
      ] 
    }
Example VPC Endpoint policy — Lambda endpoint
{ 
      "Statement": [ 
          { 
              "Action": "lambda:InvokeFunction", 
              "Effect": "Allow", 
              "Principal": { 
                  "Service": [ 
                      "lambda.amazonaws.com" 
                  ] 
              }, 
              "Resource": "*" 
          } 
      ] 
  }
Create the event source mapping
Create an event source mapping to tell Lambda to send records from an Amazon MQ broker to a 
Lambda function. You can create multiple event source mappings to process the same data with 
multiple functions, or to process items from multiple sources with a single function.
To conﬁgure your function to read from Amazon MQ, add the required permissions and create an
MQ trigger in the Lambda console.
To read records from an Amazon MQ broker, your Lambda function needs the following 
permissions. You grant Lambda permission to interact with your Amazon MQ broker and its 
underlying resouces by adding permission statements to your function execution role:
• mq:DescribeBroker
• secretsmanager:GetSecretValue
• ec2:CreateNetworkInterface
• ec2:DeleteNetworkInterface
• ec2:DescribeNetworkInterfaces
• ec2:DescribeSecurityGroups
• ec2:DescribeSubnets
Conﬁgure event source
1454

AWS Lambda
Developer Guide
• ec2:DescribeVpcs
• logs:CreateLogGroup
• logs:CreateLogStream
• logs:PutLogEvents
Note
When using an encrypted customer managed key, add the kms:Decrypt permission as 
well.
To add permissions and create a trigger
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Choose the Conﬁguration tab, and then choose Permissions.
4.
Under Role name, choose the link to your execution role. This link opens the role in the IAM 
console.
5.
Choose Add permissions, and then choose Create inline policy.
6.
In the Policy editor, choose JSON. Enter the following policy. Your function needs these 
permissions to read from an Amazon MQ broker.
JSON
{ 
    "Version": "2012-10-17", 
Conﬁgure event source
1455

AWS Lambda
Developer Guide
    "Statement": [ 
      { 
        "Effect": "Allow", 
        "Action": [ 
          "mq:DescribeBroker", 
          "secretsmanager:GetSecretValue", 
          "ec2:CreateNetworkInterface", 
          "ec2:DeleteNetworkInterface", 
          "ec2:DescribeNetworkInterfaces",  
          "ec2:DescribeSecurityGroups", 
          "ec2:DescribeSubnets", 
          "ec2:DescribeVpcs", 
          "logs:CreateLogGroup", 
          "logs:CreateLogStream",  
          "logs:PutLogEvents"   
        ], 
        "Resource": "*" 
      } 
    ] 
  }
Note
When using an encrypted customer managed key, you must also add the
kms:Decrypt permission.
7.
Choose Next. Enter a policy name and then choose Create policy.
8.
Go back to your function in the Lambda console. Under Function overview, choose Add 
trigger.
9.
Choose the MQ trigger type.
10. Conﬁgure the required options, and then choose Add.
Conﬁgure event source
1456

AWS Lambda
Developer Guide
Lambda supports the following options for Amazon MQ event sources:
• MQ broker – Select an Amazon MQ broker.
• Batch size – Set the maximum number of messages to retrieve in a single batch.
• Queue name – Enter the Amazon MQ queue to consume.
• Source access conﬁguration – Enter virtual host information and the Secrets Manager secret 
that stores your broker credentials.
• Enable trigger – Disable the trigger to stop processing records.
To enable or disable the trigger (or delete it), choose the MQ trigger in the designer. To reconﬁgure 
the trigger, use the event source mapping API operations.
Event source mapping parameters
All Lambda event source types share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
Amazon MQ and RabbitMQ.
Parameter
Required
Default
Notes
BatchSize
N
100
Maximum: 10,000
Enabled
N
true
none
FunctionName
Y
N/A
none
FilterCriteria
N
N/A
Control which events 
Lambda sends to 
your function
MaximumBa 
tchingWindowInSeco 
nds
N
500 ms
Batching behavior
Queues
N
N/A
The name of the 
Amazon MQ broker 
destination queue to 
consume.
Parameters
1457

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
SourceAccessConﬁg 
urations
N
N/A
For ActiveMQ, 
BASIC_AUTH 
credentials. For 
RabbitMQ, can 
contain both 
BASIC_AUTH 
credentials and 
VIRTUAL_HOST 
information.
Filter events from an Amazon MQ event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for Amazon MQ event sources.
Note
Amazon MQ event source mappings only support ﬁltering on the data key.
Topics
• Amazon MQ event ﬁltering basics
Amazon MQ event ﬁltering basics
Suppose your Amazon MQ message queue contains messages either in valid JSON format or as 
plain strings. An example record would look like the following, with the data converted to a Base64 
encoded string in the data ﬁeld.
ActiveMQ
{  
Event ﬁltering
1458

AWS Lambda
Developer Guide
    "messageID": "ID:b-9bcfa592-423a-4942-879d-eb284b418fc8-1.mq.us-
east-2.amazonaws.com-37557-1234520418293-4:1:1:1:1",  
    "messageType": "jms/text-message", 
    "deliveryMode": 1, 
    "replyTo": null, 
    "type": null, 
    "expiration": "60000", 
    "priority": 1, 
    "correlationId": "myJMSCoID", 
    "redelivered": false, 
    "destination": {  
      "physicalName": "testQueue"  
    }, 
    "data":"QUJDOkFBQUE=", 
    "timestamp": 1598827811958, 
    "brokerInTime": 1598827811958,  
    "brokerOutTime": 1598827811959,  
    "properties": { 
      "index": "1", 
      "doAlarm": "false", 
      "myCustomProperty": "value" 
    }
}
RabbitMQ
{ 
    "basicProperties": { 
        "contentType": "text/plain", 
        "contentEncoding": null, 
        "headers": { 
            "header1": { 
                "bytes": [ 
                  118, 
                  97, 
                  108, 
                  117, 
                  101, 
                  49 
                ] 
            }, 
            "header2": { 
                "bytes": [ 
Event ﬁltering
1459

AWS Lambda
Developer Guide
                  118, 
                  97, 
                  108, 
                  117, 
                  101, 
                  50 
                ] 
            }, 
            "numberInHeader": 10 
        }, 
        "deliveryMode": 1, 
        "priority": 34, 
        "correlationId": null, 
        "replyTo": null, 
        "expiration": "60000", 
        "messageId": null, 
        "timestamp": "Jan 1, 1970, 12:33:41 AM", 
        "type": null, 
        "userId": "AIDACKCEVSQ6C2EXAMPLE", 
        "appId": null, 
        "clusterId": null, 
        "bodySize": 80 
        }, 
    "redelivered": false, 
    "data": "eyJ0aW1lb3V0IjowLCJkYXRhIjoiQ1pybWYwR3c4T3Y0YnFMUXhENEUifQ=="
}
For both Active MQ and Rabbit MQ brokers, you can use event ﬁltering to ﬁlter records using the
data key. Suppose your Amazon MQ queue contains messages in the following JSON format.
{ 
    "timeout": 0, 
    "IPAddress": "203.0.113.254"
}
To ﬁlter only those records where the timeout ﬁeld is greater than 0, the FilterCriteria
object would be as follows.
{ 
    "Filters": [ 
        { 
Event ﬁltering
1460

AWS Lambda
Developer Guide
            "Pattern": "{ \"data\" : { \"timeout\" : [ { \"numeric\": [ \">\", 
 0] } } ] } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "data": { 
        "timeout": [ { "numeric": [ ">", 0 ] } ] 
        }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
to add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "data" : { "timeout" : [ { "numeric": [ ">", 0 ] } ] } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:mq:us-east-2:123456789012:broker:my-
broker:b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : { \"timeout\" : 
 [ { \"numeric\": [ \">\", 0 ] } ] } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : { \"timeout\" : 
 [ { \"numeric\": [ \">\", 0 ] } ] } }"}]}'
Event ﬁltering
1461

AWS Lambda
Developer Guide
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : { \"timeout\" : 
 [ { \"numeric\": [ \">\", 0 ] } ] } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "data" : { "timeout" : [ { "numeric": [ ">", 0 ] } ] } }'
With Amazon MQ, you can also ﬁlter records where the message is a plain string. Suppose you 
want to process only records where the message begins with "Result: ". The FilterCriteria
object would look as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"data\" : [ { \"prefix\": \"Result: \" } ] }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "data": [ 
        { 
        "prefix": "Result: " 
        } 
    ]
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Event ﬁltering
1462

AWS Lambda
Developer Guide
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "data" : [ { "prefix": "Result: " } ] }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:mq:us-east-2:123456789012:broker:my-
broker:b-8ac7cc01-5898-482d-be2f-a6b596050ea8 \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : [ { \"prefix\": 
 \"Result: \" } ] }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"data\" : [ { \"prefix\": 
 \"Result: \" } ] }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "data" : [ { "prefix": "Result " } ] }'
Amazon MQ messages must be UTF-8 encoded strings, either plain strings or in JSON format. 
That's because Lambda decodes Amazon MQ byte arrays into UTF-8 before applying ﬁlter criteria. 
If your messages use another encoding, such as UTF-16 or ASCII, or if the message format doesn't 
match the FilterCriteria format, Lambda processes metadata ﬁlters only. The following table 
summarizes the speciﬁc behavior:
Event ﬁltering
1463

AWS Lambda
Developer Guide
Incoming message format
Filter pattern format for 
message properties
Resulting action
Plain string
Plain string
Lambda ﬁlters based on your 
ﬁlter criteria.
Plain string
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Plain string
Valid JSON
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Plain string
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Non-UTF-8 encoded string
JSON, plain string, or no 
pattern
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Troubleshoot Amazon MQ event source mapping errors
When a Lambda function encounters an unrecoverable error, your Amazon MQ consumer stops 
processing records. Any other consumers can continue processing, provided that they do not 
encounter the same error. To determine the potential cause of a stopped consumer, check the
StateTransitionReason ﬁeld in the return details of your EventSourceMapping for one of 
the following codes:
Troubleshoot
1464

AWS Lambda
Developer Guide
ESM_CONFIG_NOT_VALID
The event source mapping conﬁguration is not valid.
EVENT_SOURCE_AUTHN_ERROR
Lambda failed to authenticate the event source.
EVENT_SOURCE_AUTHZ_ERROR
Lambda does not have the required permissions to access the event source.
FUNCTION_CONFIG_NOT_VALID
The function's conﬁguration is not valid.
Records also go unprocessed if Lambda drops them due to their size. The size limit for Lambda 
records is 6 MB. To redeliver messages upon function error, you can use a dead-letter queue (DLQ). 
For more information, see Message Redelivery and DLQ Handling on the Apache ActiveMQ website 
and Reliability Guide on the RabbitMQ website.
Note
Lambda does not support custom redelivery policies. Instead, Lambda uses a policy with 
the default values from the Redelivery Policy page on the Apache ActiveMQ website, with
maximumRedeliveries set to 6.
Troubleshoot
1465

AWS Lambda
Developer Guide
Using AWS Lambda with Amazon RDS
You can connect a Lambda function to an Amazon Relational Database Service (Amazon RDS) 
database directly and through an Amazon RDS Proxy. Direct connections are useful in simple 
scenarios, and proxies are recommended for production. A database proxy manages a pool of 
shared database connections which enables your function to reach high concurrency levels without 
exhausting database connections.
We recommend using Amazon RDS Proxy for Lambda functions that make frequent short database 
connections, or open and close large numbers of database connections. For more information, see 
Automatically connecting a Lambda function and a DB instance in the Amazon Relational Database 
Service Developer Guide.
Tip
To quickly connect a Lambda function to an Amazon RDS database, you can use the in-
console guided wizard. To open the wizard, do the following:
1.
Open the Functions page of the Lambda console.
2.
Select the function you want to connect a database to.
3.
On the Conﬁguration tab, select RDS databases.
4.
Choose Connect to RDS database.
After you've connected your function to a database, you can create a proxy by choosing
Add proxy.
Conﬁguring your function to work with RDS resources
In the Lambda console, you can provision, and conﬁgure, Amazon RDS database instances and 
proxy resources. You can do this by navigating to RDS databases under the Conﬁguration tab. 
Alternatively, you can also create and conﬁgure connections to Lambda functions in the Amazon 
RDS console. When conﬁguring an RDS database instance to use with Lambda, note the following 
criteria:
• To connect to a database, your function must be in the same Amazon VPC where your database 
runs.
RDS
1466

AWS Lambda
Developer Guide
• You can use Amazon RDS databases with MySQL, MariaDB, PostgreSQL, or Microsoft SQL Server 
engines.
• You can also use Aurora DB clusters with MySQL or PostgreSQL engines.
• You need to provide a Secrets Manager secret for database authentication.
• An IAM role must provide permission to use the secret, and a trust policy must allow Amazon 
RDS to assume the role.
• The IAM principal that uses the console to conﬁgure the Amazon RDS resource, and connect it to 
your function must have the following permissions:
Example permissions policy
Note
You need the Amazon RDS Proxy permissions only if you conﬁgure an Amazon RDS Proxy 
to manage a pool of your database connections.
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Effect": "Allow", 
      "Action": [ 
        "ec2:CreateSecurityGroup", 
        "ec2:DescribeSecurityGroups", 
        "ec2:DescribeSubnets", 
        "ec2:DescribeVpcs", 
        "ec2:AuthorizeSecurityGroupIngress", 
        "ec2:AuthorizeSecurityGroupEgress", 
        "ec2:RevokeSecurityGroupEgress", 
        "ec2:CreateNetworkInterface", 
        "ec2:DeleteNetworkInterface", 
        "ec2:DescribeNetworkInterfaces" 
      ], 
      "Resource": "*" 
    }, 
    { 
Conﬁguring your function to work with RDS resources
1467

AWS Lambda
Developer Guide
      "Effect": "Allow", 
      "Action": [ 
        "rds-db:connect", 
        "rds:CreateDBProxy", 
        "rds:CreateDBInstance", 
        "rds:CreateDBSubnetGroup", 
        "rds:DescribeDBClusters", 
        "rds:DescribeDBInstances", 
        "rds:DescribeDBSubnetGroups", 
        "rds:DescribeDBProxies", 
        "rds:DescribeDBProxyTargets", 
        "rds:DescribeDBProxyTargetGroups", 
        "rds:RegisterDBProxyTargets", 
        "rds:ModifyDBInstance", 
        "rds:ModifyDBProxy" 
      ], 
      "Resource": "*" 
    }, 
    { 
      "Effect": "Allow", 
      "Action": [ 
        "lambda:CreateFunction", 
        "lambda:ListFunctions", 
        "lambda:UpdateFunctionConfiguration" 
      ], 
      "Resource": "*" 
    }, 
    { 
      "Effect": "Allow", 
      "Action": [ 
        "iam:AttachRolePolicy", 
        "iam:AttachPolicy", 
        "iam:CreateRole", 
        "iam:CreatePolicy" 
      ], 
      "Resource": "*" 
    }, 
    { 
      "Effect": "Allow", 
      "Action": [ 
        "secretsmanager:GetResourcePolicy", 
        "secretsmanager:GetSecretValue", 
        "secretsmanager:DescribeSecret", 
        "secretsmanager:ListSecretVersionIds", 
Conﬁguring your function to work with RDS resources
1468

AWS Lambda
Developer Guide
        "secretsmanager:CreateSecret" 
      ], 
      "Resource": "*" 
    } 
  ]
}
Amazon RDS charges an hourly rate for proxies based on the database instance size, see RDS Proxy 
pricing for details. For more information on proxy connections in general, see Using Amazon RDS 
Proxy in the Amazon RDS User Guide.
SSL/TLS requirements for Amazon RDS connections
To make secure SSL/TLS connections to an Amazon RDS database instance, your Lambda function 
must verify the database server's identity using a trusted certiﬁcate. Lambda handles these 
certiﬁcates diﬀerently depending on your deployment package type:
• .zip ﬁle archives: Lambda's managed runtimes include both Certiﬁcate Authority (CA) certiﬁcates 
and the certiﬁcates required for connections to Amazon RDS database instances. It might take 
up to 4 weeks for Amazon RDS certiﬁcates for new AWS Regions to be added to the Lambda 
managed runtimes.
• Container images: AWS base images include only CA certiﬁcates. If your function connects to an 
Amazon RDS database instance, you must include the appropriate certiﬁcates in your container 
image. In your Dockerﬁle, download the certiﬁcate bundle that corresponds with the AWS Region 
where you host your database. Example:
RUN curl https://truststore.pki.rds.amazonaws.com/us-east-1/us-east-1-bundle.pem -o /
us-east-1-bundle.pem
This command downloads the Amazon RDS certiﬁcate bundle and saves it at the absolute path
/us-east-1-bundle.pem in your container's root directory. When conﬁguring the database 
connection in your function code, you must reference this exact path. Example:
Node.js
The readFileSync function is required because Node.js database clients need the actual 
certiﬁcate content in memory, not just the path to the certiﬁcate ﬁle. Without readFileSync, 
Conﬁguring your function to work with RDS resources
1469

AWS Lambda
Developer Guide
the client interprets the path string as certiﬁcate content, resulting in a "self-signed certiﬁcate 
in certiﬁcate chain" error.
Example Node.js connection conﬁg for OCI function
import { readFileSync } from 'fs';
// ...
let connectionConfig = { 
    host: process.env.ProxyHostName, 
    user: process.env.DBUserName, 
    password: token, 
    database: process.env.DBName, 
     ssl: { 
        ca: readFileSync('/us-east-1-bundle.pem') // Load RDS certificate content 
 from file into memory 
    }
};
Python
Example Python connection conﬁg for OCI function
connection = pymysql.connect( 
    host=proxy_host_name, 
    user=db_username, 
    password=token, 
    db=db_name, 
    port=port, 
     ssl={'ca': '/us-east-1-bundle.pem'}  #Path to the certificate in container
)
Java
For Java functions using JDBC connections, the connection string must include:
• useSSL=true
• requireSSL=true
• An sslCA parameter that points to the location of the Amazon RDS certiﬁcate in the 
container image
Conﬁguring your function to work with RDS resources
1470

AWS Lambda
Developer Guide
Example Java connection string for OCI function
// Define connection string
String connectionString = String.format("jdbc:mysql://%s:%s/%s?
useSSL=true&requireSSL=true&sslCA=/us-east-1-bundle.pem", // Path to the certificate 
 in container 
        System.getenv("ProxyHostName"), 
        System.getenv("Port"), 
        System.getenv("DBName"));
.NET
Example .NET connection string for MySQL connection in OCI function
/// Build the Connection String with the Token  
string connectionString = 
 $"Server={Environment.GetEnvironmentVariable("RDS_ENDPOINT")};" + 
                         $"Port={Environment.GetEnvironmentVariable("RDS_PORT")};" + 
                         
 $"Uid={Environment.GetEnvironmentVariable("RDS_USERNAME")};" + 
                         $"Pwd={authToken};" + 
                          "SslMode=Required;" + 
                         "SslCa=/us-east-1-bundle.pem";  // Path to the certificate 
 in container
Go
For Go functions using MySQL connections, load the Amazon RDS certiﬁcate into a certiﬁcate 
pool and register it with the MySQL driver. The connection string must then reference this 
conﬁguration using the tls parameter.
Example Go code for MySQL connection in OCI function
import ( 
    "crypto/tls" 
    "crypto/x509" 
    "os" 
    "github.com/go-sql-driver/mysql"
)
Conﬁguring your function to work with RDS resources
1471

AWS Lambda
Developer Guide
...
// Create certificate pool and register TLS config
rootCertPool := x509.NewCertPool()
pem, err := os.ReadFile("/us-east-1-bundle.pem")  // Path to the certificate in 
 container
if err != nil { 
    panic("failed to read certificate file: " + err.Error())
}
if ok := rootCertPool.AppendCertsFromPEM(pem); !ok { 
    panic("failed to append PEM")
}
mysql.RegisterTLSConfig("custom", &tls.Config{ 
    RootCAs: rootCertPool,
})
dsn := fmt.Sprintf("%s:%s@tcp(%s)/%s?allowCleartextPasswords=true&tls=custom", 
    dbUser, authenticationToken, dbEndpoint, dbName,
)
Ruby
Example Ruby connection conﬁg for OCI function
conn = Mysql2::Client.new( 
    host: endpoint, 
    username: user, 
    password: token, 
    port: port, 
    database: db_name, 
     sslca: '/us-east-1-bundle.pem',  # Path to the certificate in container 
     sslverify: true
)
Connecting to an Amazon RDS database in a Lambda function
The following code examples shows how to implement a Lambda function that connects to an 
Amazon RDS database. The function makes a simple database request and returns the result.
Connecting to an Amazon RDS database in a Lambda function
1472

AWS Lambda
Developer Guide
Note
These code examples are valid for .zip deployment packages only. If you're deploying your 
function using a container image, you must specify the Amazon RDS certiﬁcate ﬁle in your 
function code, as explained in the preceding section.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using .NET.
using System.Data;
using System.Text.Json;
using Amazon.Lambda.APIGatewayEvents;
using Amazon.Lambda.Core;
using MySql.Data.MySqlClient;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace aws_rds;
public class InputModel
{ 
    public string key1 { get; set; } 
    public string key2 { get; set; }
}
public class Function
{ 
    /// <summary> 
Connecting to an Amazon RDS database in a Lambda function
1473

AWS Lambda
Developer Guide
    // Handles the Lambda function execution for connecting to RDS using IAM 
 authentication. 
    /// </summary> 
    /// <param name="input">The input event data passed to the Lambda function</
param> 
    /// <param name="context">The Lambda execution context that provides runtime 
 information</param> 
    /// <returns>A response object containing the execution result</returns> 
    public async Task<APIGatewayProxyResponse> 
 FunctionHandler(APIGatewayProxyRequest request, ILambdaContext context) 
    { 
        // Sample Input: {"body": "{\"key1\":\"20\", \"key2\":\"25\"}"} 
        var input = JsonSerializer.Deserialize<InputModel>(request.Body); 
        /// Obtain authentication token 
        var authToken = RDSAuthTokenGenerator.GenerateAuthToken( 
            Environment.GetEnvironmentVariable("RDS_ENDPOINT"), 
            Convert.ToInt32(Environment.GetEnvironmentVariable("RDS_PORT")), 
            Environment.GetEnvironmentVariable("RDS_USERNAME") 
        ); 
        /// Build the Connection String with the Token  
        string connectionString = 
 $"Server={Environment.GetEnvironmentVariable("RDS_ENDPOINT")};" + 
                                  
 $"Port={Environment.GetEnvironmentVariable("RDS_PORT")};" + 
                                  
 $"Uid={Environment.GetEnvironmentVariable("RDS_USERNAME")};" + 
                                  $"Pwd={authToken};"; 
        try 
        { 
            await using var connection = new MySqlConnection(connectionString); 
            await connection.OpenAsync(); 
            const string sql = "SELECT @param1 + @param2 AS Sum"; 
            await using var command = new MySqlCommand(sql, connection); 
            command.Parameters.AddWithValue("@param1", int.Parse(input.key1 ?? 
 "0")); 
            command.Parameters.AddWithValue("@param2", int.Parse(input.key2 ?? 
 "0")); 
Connecting to an Amazon RDS database in a Lambda function
1474

AWS Lambda
Developer Guide
            await using var reader = await command.ExecuteReaderAsync(); 
            if (await reader.ReadAsync()) 
            { 
                int result = reader.GetInt32("Sum"); 
                //Sample Response: {"statusCode":200,"body":"{\"message\":\"The 
 sum is: 45\"}","isBase64Encoded":false} 
                return new APIGatewayProxyResponse 
                { 
                    StatusCode = 200, 
                    Body = JsonSerializer.Serialize(new { message = $"The sum is: 
 {result}" }) 
                }; 
            } 
        } 
        catch (Exception ex) 
        { 
            Console.WriteLine($"Error: {ex.Message}"); 
        } 
        return new APIGatewayProxyResponse 
        { 
            StatusCode = 500, 
            Body = JsonSerializer.Serialize(new { error = "Internal server 
 error" }) 
        }; 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function
1475

AWS Lambda
Developer Guide
Connecting to an Amazon RDS database in a Lambda function using Go.
/*
Golang v2 code here.
*/
package main
import ( 
 "context" 
 "database/sql" 
 "encoding/json" 
 "fmt" 
 "os" 
 "github.com/aws/aws-lambda-go/lambda" 
 "github.com/aws/aws-sdk-go-v2/config" 
 "github.com/aws/aws-sdk-go-v2/feature/rds/auth" 
 _ "github.com/go-sql-driver/mysql"
)
type MyEvent struct { 
 Name string `json:"name"`
}
func HandleRequest(event *MyEvent) (map[string]interface{}, error) { 
 var dbName string = os.Getenv("DatabaseName") 
 var dbUser string = os.Getenv("DatabaseUser") 
 var dbHost string = os.Getenv("DBHost") // Add hostname without https 
 var dbPort int = os.Getenv("Port")      // Add port number 
 var dbEndpoint string = fmt.Sprintf("%s:%d", dbHost, dbPort) 
 var region string = os.Getenv("AWS_REGION") 
 cfg, err := config.LoadDefaultConfig(context.TODO()) 
 if err != nil { 
  panic("configuration error: " + err.Error()) 
 } 
 authenticationToken, err := auth.BuildAuthToken( 
  context.TODO(), dbEndpoint, region, dbUser, cfg.Credentials) 
 if err != nil { 
  panic("failed to create authentication token: " + err.Error()) 
 } 
Connecting to an Amazon RDS database in a Lambda function
1476

AWS Lambda
Developer Guide
 dsn := fmt.Sprintf("%s:%s@tcp(%s)/%s?tls=true&allowCleartextPasswords=true", 
  dbUser, authenticationToken, dbEndpoint, dbName, 
 ) 
 db, err := sql.Open("mysql", dsn) 
 if err != nil { 
  panic(err) 
 } 
 defer db.Close() 
 var sum int 
 err = db.QueryRow("SELECT ?+? AS sum", 3, 2).Scan(&sum) 
 if err != nil { 
  panic(err) 
 } 
 s := fmt.Sprint(sum) 
 message := fmt.Sprintf("The selected sum is: %s", s) 
 messageBytes, err := json.Marshal(message) 
 if err != nil { 
  return nil, err 
 } 
 messageString := string(messageBytes) 
 return map[string]interface{}{ 
  "statusCode": 200, 
  "headers":    map[string]string{"Content-Type": "application/json"}, 
  "body":       messageString, 
 }, nil
}
func main() { 
 lambda.Start(HandleRequest)
}
Connecting to an Amazon RDS database in a Lambda function
1477

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using Java.
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.APIGatewayProxyRequestEvent;
import com.amazonaws.services.lambda.runtime.events.APIGatewayProxyResponseEvent;
import software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.rdsdata.RdsDataClient;
import software.amazon.awssdk.services.rdsdata.model.ExecuteStatementRequest;
import software.amazon.awssdk.services.rdsdata.model.ExecuteStatementResponse;
import software.amazon.awssdk.services.rdsdata.model.Field;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
public class RdsLambdaHandler implements 
 RequestHandler<APIGatewayProxyRequestEvent, APIGatewayProxyResponseEvent> { 
    @Override 
    public APIGatewayProxyResponseEvent handleRequest(APIGatewayProxyRequestEvent 
 event, Context context) { 
        APIGatewayProxyResponseEvent response = new 
 APIGatewayProxyResponseEvent(); 
        try { 
            // Obtain auth token 
            String token = createAuthToken(); 
            // Define connection configuration 
Connecting to an Amazon RDS database in a Lambda function
1478

AWS Lambda
Developer Guide
            String connectionString = String.format("jdbc:mysql://%s:%s/%s?
useSSL=true&requireSSL=true", 
                    System.getenv("ProxyHostName"), 
                    System.getenv("Port"), 
                    System.getenv("DBName")); 
            // Establish a connection to the database 
            try (Connection connection = 
 DriverManager.getConnection(connectionString, System.getenv("DBUserName"), 
 token); 
                 PreparedStatement statement = 
 connection.prepareStatement("SELECT ? + ? AS sum")) { 
                statement.setInt(1, 3); 
                statement.setInt(2, 2); 
                try (ResultSet resultSet = statement.executeQuery()) { 
                    if (resultSet.next()) { 
                        int sum = resultSet.getInt("sum"); 
                        response.setStatusCode(200); 
                        response.setBody("The selected sum is: " + sum); 
                    } 
                } 
            } 
        } catch (Exception e) { 
            response.setStatusCode(500); 
            response.setBody("Error: " + e.getMessage()); 
        } 
        return response; 
    } 
    private String createAuthToken() { 
        // Create RDS Data Service client 
        RdsDataClient rdsDataClient = RdsDataClient.builder() 
                .region(Region.of(System.getenv("AWS_REGION"))) 
                .credentialsProvider(DefaultCredentialsProvider.create()) 
                .build(); 
        // Define authentication request 
        ExecuteStatementRequest request = ExecuteStatementRequest.builder() 
                .resourceArn(System.getenv("ProxyHostName")) 
                .secretArn(System.getenv("DBUserName")) 
Connecting to an Amazon RDS database in a Lambda function
1479

AWS Lambda
Developer Guide
                .database(System.getenv("DBName")) 
                .sql("SELECT 'RDS IAM Authentication'") 
                .build(); 
        // Execute request and obtain authentication token 
        ExecuteStatementResponse response = 
 rdsDataClient.executeStatement(request); 
        Field tokenField = response.records().get(0).get(0); 
        return tokenField.stringValue(); 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using JavaScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
/*  
Node.js code here.
*/
// ES6+ example
import { Signer } from "@aws-sdk/rds-signer";
import mysql from 'mysql2/promise';
async function createAuthToken() { 
  // Define connection authentication parameters 
  const dbinfo = { 
    hostname: process.env.ProxyHostName, 
    port: process.env.Port, 
    username: process.env.DBUserName, 
Connecting to an Amazon RDS database in a Lambda function
1480

AWS Lambda
Developer Guide
    region: process.env.AWS_REGION, 
  } 
  // Create RDS Signer object 
  const signer = new Signer(dbinfo); 
  // Request authorization token from RDS, specifying the username 
  const token = await signer.getAuthToken(); 
  return token;
}
async function dbOps() { 
  // Obtain auth token 
  const token = await createAuthToken(); 
  // Define connection configuration 
  let connectionConfig = { 
    host: process.env.ProxyHostName, 
    user: process.env.DBUserName, 
    password: token, 
    database: process.env.DBName, 
    ssl: 'Amazon RDS' 
  } 
  // Create the connection to the DB 
  const conn = await mysql.createConnection(connectionConfig); 
  // Obtain the result of the query 
  const [res,] = await conn.execute('select ?+? as sum', [3, 2]); 
  return res;
}
export const handler = async (event) => { 
  // Execute database flow 
  const result = await dbOps(); 
  // Return result 
  return { 
    statusCode: 200, 
    body: JSON.stringify("The selected sum is: " + result[0].sum) 
  }
};
Connecting to an Amazon RDS database in a Lambda function
1481

AWS Lambda
Developer Guide
Connecting to an Amazon RDS database in a Lambda function using TypeScript.
import { Signer } from "@aws-sdk/rds-signer";
import mysql from 'mysql2/promise';
// RDS settings
// Using '!' (non-null assertion operator) to tell the TypeScript compiler that 
 the DB settings are not null or undefined,
const proxy_host_name = process.env.PROXY_HOST_NAME!
const port = parseInt(process.env.PORT!)
const db_name = process.env.DB_NAME!
const db_user_name = process.env.DB_USER_NAME!
const aws_region = process.env.AWS_REGION!
async function createAuthToken(): Promise<string> { 
    // Create RDS Signer object 
    const signer = new Signer({ 
        hostname: proxy_host_name, 
        port: port, 
        region: aws_region, 
        username: db_user_name 
    }); 
    // Request authorization token from RDS, specifying the username 
    const token = await signer.getAuthToken(); 
    return token;
}
async function dbOps(): Promise<mysql.QueryResult | undefined> { 
    try { 
        // Obtain auth token 
        const token = await createAuthToken(); 
        const conn = await mysql.createConnection({ 
            host: proxy_host_name, 
            user: db_user_name, 
            password: token, 
            database: db_name, 
            ssl: 'Amazon RDS' // Ensure you have the CA bundle for SSL connection 
        }); 
        const [rows, fields] = await conn.execute('SELECT ? + ? AS sum', [3, 2]); 
        console.log('result:', rows); 
Connecting to an Amazon RDS database in a Lambda function
1482

AWS Lambda
Developer Guide
        return rows; 
    } 
    catch (err) { 
        console.log(err); 
    }
}
export const lambdaHandler = async (event: any): Promise<{ statusCode: number; 
 body: string }> => { 
    // Execute database flow 
    const result = await dbOps(); 
    // Return error is result is undefined 
    if (result == undefined) 
        return { 
            statusCode: 500, 
            body: JSON.stringify(`Error with connection to DB host`) 
        } 
    // Return result 
    return { 
        statusCode: 200, 
        body: JSON.stringify(`The selected sum is: ${result[0].sum}`) 
    };
};
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using PHP.
<?php
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
Connecting to an Amazon RDS database in a Lambda function
1483

AWS Lambda
Developer Guide
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
use Bref\Event\Handler as StdHandler;
use Bref\Logger\StderrLogger;
use Aws\Rds\AuthTokenGenerator;
use Aws\Credentials\CredentialProvider;
require __DIR__ . '/vendor/autoload.php';
class Handler implements StdHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    private function getAuthToken(): string { 
        // Define connection authentication parameters 
        $dbConnection = [ 
            'hostname' => getenv('DB_HOSTNAME'), 
            'port' => getenv('DB_PORT'), 
            'username' => getenv('DB_USERNAME'), 
            'region' => getenv('AWS_REGION'), 
        ]; 
        // Create RDS AuthTokenGenerator object 
        $generator = new 
 AuthTokenGenerator(CredentialProvider::defaultProvider()); 
        // Request authorization token from RDS, specifying the username 
        return $generator->createToken( 
            $dbConnection['hostname'] . ':' . $dbConnection['port'], 
            $dbConnection['region'], 
            $dbConnection['username'] 
        ); 
    } 
    private function getQueryResults() { 
        // Obtain auth token 
        $token = $this->getAuthToken(); 
Connecting to an Amazon RDS database in a Lambda function
1484

AWS Lambda
Developer Guide
        // Define connection configuration 
        $connectionConfig = [ 
            'host' => getenv('DB_HOSTNAME'), 
            'user' => getenv('DB_USERNAME'), 
            'password' => $token, 
            'database' => getenv('DB_NAME'), 
        ]; 
        // Create the connection to the DB 
        $conn = new PDO( 
            
 "mysql:host={$connectionConfig['host']};dbname={$connectionConfig['database']}", 
            $connectionConfig['user'], 
            $connectionConfig['password'], 
            [ 
                PDO::MYSQL_ATTR_SSL_CA => '/path/to/rds-ca-2019-root.pem', 
                PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT => true, 
            ] 
        ); 
        // Obtain the result of the query 
        $stmt = $conn->prepare('SELECT ?+? AS sum'); 
        $stmt->execute([3, 2]); 
        return $stmt->fetch(PDO::FETCH_ASSOC); 
    } 
    /** 
     * @param mixed $event 
     * @param Context $context 
     * @return array 
     */ 
    public function handle(mixed $event, Context $context): array 
    { 
        $this->logger->info("Processing query"); 
        // Execute database flow 
        $result = $this->getQueryResults(); 
        return [ 
            'sum' => $result['sum'] 
        ]; 
    }
}
Connecting to an Amazon RDS database in a Lambda function
1485

AWS Lambda
Developer Guide
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using Python.
import json
import os
import boto3
import pymysql
# RDS settings
proxy_host_name = os.environ['PROXY_HOST_NAME']
port = int(os.environ['PORT'])
db_name = os.environ['DB_NAME']
db_user_name = os.environ['DB_USER_NAME']
aws_region = os.environ['AWS_REGION']
# Fetch RDS Auth Token
def get_auth_token(): 
    client = boto3.client('rds') 
    token = client.generate_db_auth_token( 
        DBHostname=proxy_host_name, 
        Port=port 
        DBUsername=db_user_name 
        Region=aws_region 
    ) 
    return token
def lambda_handler(event, context): 
    token = get_auth_token() 
Connecting to an Amazon RDS database in a Lambda function
1486

AWS Lambda
Developer Guide
    try: 
        connection = pymysql.connect( 
            host=proxy_host_name, 
            user=db_user_name, 
            password=token, 
            db=db_name, 
            port=port, 
            ssl={'ca': 'Amazon RDS'}  # Ensure you have the CA bundle for SSL 
 connection 
        ) 
         
        with connection.cursor() as cursor: 
            cursor.execute('SELECT %s + %s AS sum', (3, 2)) 
            result = cursor.fetchone() 
        return result 
         
    except Exception as e: 
        return (f"Error: {str(e)}")  # Return an error message if an exception 
 occurs  
     
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using Ruby.
# Ruby code here.
require 'aws-sdk-rds'
require 'json'
require 'mysql2'
def lambda_handler(event:, context:) 
  endpoint = ENV['DBEndpoint'] # Add the endpoint without https" 
Connecting to an Amazon RDS database in a Lambda function
1487

AWS Lambda
Developer Guide
  port = ENV['Port']           # 3306 
  user = ENV['DBUser'] 
  region = ENV['DBRegion']     # 'us-east-1' 
  db_name = ENV['DBName'] 
  credentials = Aws::Credentials.new( 
    ENV['AWS_ACCESS_KEY_ID'], 
    ENV['AWS_SECRET_ACCESS_KEY'], 
    ENV['AWS_SESSION_TOKEN'] 
  ) 
  rds_client = Aws::RDS::AuthTokenGenerator.new( 
    region: region,  
    credentials: credentials 
  ) 
  token = rds_client.auth_token( 
    endpoint: endpoint+ ':' + port, 
    user_name: user, 
    region: region 
  ) 
  begin 
    conn = Mysql2::Client.new( 
      host: endpoint, 
      username: user, 
      password: token, 
      port: port, 
      database: db_name, 
      sslca: '/var/task/global-bundle.pem',  
      sslverify: true, 
      enable_cleartext_plugin: true 
    ) 
    a = 3 
    b = 2 
    result = conn.query("SELECT #{a} + #{b} AS sum").first['sum'] 
    puts result 
    conn.close 
    { 
      statusCode: 200, 
      body: result.to_json 
    } 
  rescue => e 
    puts "Database connection failed due to #{e}" 
  end
Connecting to an Amazon RDS database in a Lambda function
1488

AWS Lambda
Developer Guide
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Connecting to an Amazon RDS database in a Lambda function using Rust.
use aws_config::BehaviorVersion;
use aws_credential_types::provider::ProvideCredentials;
use aws_sigv4::{ 
    http_request::{sign, SignableBody, SignableRequest, SigningSettings}, 
    sign::v4,
};
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
use serde_json::{json, Value};
use sqlx::postgres::PgConnectOptions;
use std::env;
use std::time::{Duration, SystemTime};
const RDS_CERTS: &[u8] = include_bytes!("global-bundle.pem");
async fn generate_rds_iam_token( 
    db_hostname: &str, 
    port: u16, 
    db_username: &str,
) -> Result<String, Error> { 
    let config = aws_config::load_defaults(BehaviorVersion::v2024_03_28()).await; 
    let credentials = config 
        .credentials_provider() 
        .expect("no credentials provider found") 
        .provide_credentials() 
        .await 
        .expect("unable to load credentials"); 
    let identity = credentials.into(); 
Connecting to an Amazon RDS database in a Lambda function
1489

AWS Lambda
Developer Guide
    let region = config.region().unwrap().to_string(); 
    let mut signing_settings = SigningSettings::default(); 
    signing_settings.expires_in = Some(Duration::from_secs(900)); 
    signing_settings.signature_location = 
 aws_sigv4::http_request::SignatureLocation::QueryParams; 
    let signing_params = v4::SigningParams::builder() 
        .identity(&identity) 
        .region(&region) 
        .name("rds-db") 
        .time(SystemTime::now()) 
        .settings(signing_settings) 
        .build()?; 
    let url = format!( 
        "https://{db_hostname}:{port}/?Action=connect&DBUser={db_user}", 
        db_hostname = db_hostname, 
        port = port, 
        db_user = db_username 
    ); 
    let signable_request = 
        SignableRequest::new("GET", &url, std::iter::empty(), 
 SignableBody::Bytes(&[])) 
            .expect("signable request"); 
    let (signing_instructions, _signature) = 
        sign(signable_request, &signing_params.into())?.into_parts(); 
    let mut url = url::Url::parse(&url).unwrap(); 
    for (name, value) in signing_instructions.params() { 
        url.query_pairs_mut().append_pair(name, &value); 
    } 
    let response = url.to_string().split_off("https://".len()); 
    Ok(response)
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    run(service_fn(handler)).await
}
Connecting to an Amazon RDS database in a Lambda function
1490

AWS Lambda
Developer Guide
async fn handler(_event: LambdaEvent<Value>) -> Result<Value, Error> { 
    let db_host = env::var("DB_HOSTNAME").expect("DB_HOSTNAME must be set"); 
    let db_port = env::var("DB_PORT") 
        .expect("DB_PORT must be set") 
        .parse::<u16>() 
        .expect("PORT must be a valid number"); 
    let db_name = env::var("DB_NAME").expect("DB_NAME must be set"); 
    let db_user_name = env::var("DB_USERNAME").expect("DB_USERNAME must be set"); 
    let token = generate_rds_iam_token(&db_host, db_port, &db_user_name).await?; 
    let opts = PgConnectOptions::new() 
        .host(&db_host) 
        .port(db_port) 
        .username(&db_user_name) 
        .password(&token) 
        .database(&db_name) 
        .ssl_root_cert_from_pem(RDS_CERTS.to_vec()) 
        .ssl_mode(sqlx::postgres::PgSslMode::Require); 
    let pool = sqlx::postgres::PgPoolOptions::new() 
        .connect_with(opts) 
        .await?; 
    let result: i32 = sqlx::query_scalar("SELECT $1 + $2") 
        .bind(3) 
        .bind(2) 
        .fetch_one(&pool) 
        .await?; 
    println!("Result: {:?}", result); 
    Ok(json!({ 
        "statusCode": 200, 
        "content-type": "text/plain", 
        "body": format!("The selected sum is: {result}") 
    }))
}
Connecting to an Amazon RDS database in a Lambda function
1491

AWS Lambda
Developer Guide
Processing event notiﬁcations from Amazon RDS
You can use Lambda to process event notiﬁcations from an Amazon RDS database. Amazon RDS 
sends notiﬁcations to an Amazon Simple Notiﬁcation Service (Amazon SNS) topic, which you can 
conﬁgure to invoke a Lambda function. Amazon SNS wraps the message from Amazon RDS in its 
own event document and sends it to your function.
For more information about conﬁguring an Amazon RDS database to send notiﬁcations, see Using 
Amazon RDS event notiﬁcations.
Example Amazon RDS message in an Amazon SNS event
{ 
        "Records": [ 
          { 
            "EventVersion": "1.0", 
            "EventSubscriptionArn": "arn:aws:sns:us-east-2:123456789012:rds-
lambda:21be56ed-a058-49f5-8c98-aedd2564c486", 
            "EventSource": "aws:sns", 
            "Sns": { 
              "SignatureVersion": "1", 
              "Timestamp": "2023-01-02T12:45:07.000Z", 
              "Signature": "tcc6faL2yUC6dgZdmrwh1Y4cGa/ebXEkAi6RibDsvpi
+tE/1+82j...65r==", 
              "SigningCertUrl": "https://sns.us-east-2.amazonaws.com/
SimpleNotificationService-ac565b8b1a6c5d002d285f9598aa1d9b.pem", 
              "MessageId": "95df01b4-ee98-5cb9-9903-4c221d41eb5e", 
              "Message": "{\"Event Source\":\"db-instance\",\"Event Time\":\"2023-01-02 
 12:45:06.000\",\"Identifier Link\":\"https://console.aws.amazon.com/rds/home?
region=eu-west-1#dbinstance:id=dbinstanceid\",\"Source ID\":\"dbinstanceid\",\"Event ID
\":\"http://docs.amazonwebservices.com/AmazonRDS/latest/UserGuide/USER_Events.html#RDS-
EVENT-0002\",\"Event Message\":\"Finished DB Instance backup\"}",
              "MessageAttributes": {}, 
              "Type": "Notification", 
              "UnsubscribeUrl": "https://sns.us-east-2.amazonaws.com/?
Action=Unsubscribe&amp;SubscriptionArn=arn:aws:sns:us-east-2:123456789012:test-
lambda:21be56ed-a058-49f5-8c98-aedd2564c486", 
              "TopicArn":"arn:aws:sns:us-east-2:123456789012:sns-lambda", 
              "Subject": "RDS Notification Message" 
            } 
          } 
        ] 
Processing event notiﬁcations from Amazon RDS
1492

AWS Lambda
Developer Guide
      }
Complete Lambda and Amazon RDS tutorial
• Using a Lambda function to access an Amazon RDS database – From the Amazon RDS User 
Guide, learn how to use a Lambda function to write data to an Amazon RDS database through 
an Amazon RDS Proxy. Your Lambda function will read records from an Amazon SQS queue and 
write new items to a table in your database whenever a message is added.
Select a database service for your Lambda-based applications
Many serverless applications need to store and retrieve data. AWS oﬀers multiple database options 
that work with Lambda functions. Two of the most popular choices are Amazon DynamoDB, a 
NoSQL database service, and Amazon RDS, a traditional relational database solution. The following 
sections explain the key diﬀerences between these services when using them with Lambda and 
help you select the right database service for your serverless application.
To learn more about the other database services oﬀered by AWS, and to understand their use cases 
and tradeoﬀs more generally, see Choosing an AWS database service. All of the AWS database 
services are compatible with Lambda, but not all of them may be suited to your particular use case.
What are your choices when selecting a database service with Lambda?
AWS oﬀers multiple database services. For serverless applications, two of the most popular choices 
are DynamoDB and Amazon RDS.
• DynamoDB is a fully managed NoSQL database service optimized for serverless applications. It 
provides seamless scaling and consistent single-digit millisecond performance at any scale.
• Amazon RDS is a managed relational database service that supports multiple database 
engines including MySQL and PostgreSQL. It provides familiar SQL capabilities with managed 
infrastructure.
Recommendations if you already know your requirements
If you're already clear on your requirements, here are our basic recommendations:
Complete Lambda and Amazon RDS tutorial
1493

AWS Lambda
Developer Guide
We recommend DynamoDB for serverless applications that need consistent low-latency 
performance, automatic scaling, and don't require complex joins or transactions. It's particularly 
well-suited for Lambda-based applications due to its serverless nature.
Amazon RDS is a better choice when you need complex SQL queries, joins, or have existing 
applications using relational databases. However, be aware that connecting Lambda functions to 
Amazon RDS requires additional conﬁguration and can impact cold start times.
What to consider when selecting a database service
When selecting between DynamoDB and Amazon RDS for your Lambda applications, consider 
these factors:
• Connection management and cold starts
• Data access patterns
• Query complexity
• Data consistency requirements
• Scaling characteristics
• Cost model
By understanding these factors, you can select the option that best meets the needs of your 
particular use case.
Connection management and cold starts
• DynamoDB uses an HTTP API for all operations. Lambda functions can make immediate requests 
without maintaining connections, resulting in better cold start performance. Each request is 
authenticated using AWS credentials without connection overhead.
• Amazon RDS requires managing connection pools since it uses traditional database connections. 
This can impact cold starts as new Lambda instances need to establish connections. You'll need 
to implement connection pooling strategies and potentially use Amazon RDS Proxy to manage 
connections eﬀectively. Note that using Amazon RDS Proxy incurs additional costs.
Amazon RDS vs DynamoDB
1494

AWS Lambda
Developer Guide
Data access patterns
• DynamoDB works best with known access patterns and single-table designs. It's ideal for Lambda 
applications that need consistent low-latency access to data based on primary keys or secondary 
indexes.
• Amazon RDS provides ﬂexibility for complex queries and changing access patterns. It's better 
suited when your Lambda functions need to perform unique, tailored queries or complex joins 
across multiple tables.
Query complexity
• DynamoDB excels at simple, key-based operations and predeﬁned access patterns. Complex 
queries must be designed around index structures, and joins must be handled in application 
code.
• Amazon RDS supports complex SQL queries with joins, subqueries, and aggregations. This can 
simplify your Lambda function code when complex data operations are needed.
Data consistency requirements
• DynamoDB oﬀers both eventual and strong consistency options, with strong consistency 
available for single-item reads. Transactions are supported but with some limitations.
• Amazon RDS provides full atomicity, consistency, isolation, and durability (ACID) compliance and 
complex transaction support. If your Lambda functions require complex transactions or strong 
consistency across multiple records, Amazon RDS might be more suitable.
Scaling characteristics
• DynamoDB scales automatically with your workload. It can handle sudden spikes in traﬃc from 
Lambda functions without pre-provisioning. You can use on-demand capacity mode to pay only 
for what you use, perfectly matching Lambda's scaling model.
• Amazon RDS has ﬁxed capacity based on the instance size you choose. If multiple Lambda 
functions try to connect simultaneously, you may exceed your connection quota. You need to 
carefully manage connection pools and potentially implement retry logic.
Amazon RDS vs DynamoDB
1495

AWS Lambda
Developer Guide
Cost model
• DynamoDB's pricing aligns well with serverless applications. With on-demand capacity, you pay 
only for the actual reads and writes performed by your Lambda functions. There are no charges 
for idle time.
• Amazon RDS charges for the running instance regardless of usage. This can be less cost-eﬀective 
for sporadic workloads that can be typical in serverless applications. However, it might be more 
economical for high-throughput workloads with consistent usage.
Getting started with your chosen database service
Now that you've read about the criteria for selecting between DynamoDB and Amazon RDS and the 
key diﬀerences between them, you can select the option that best matches your needs and use the 
following resources to get started using it.
DynamoDB
Get started with DynamoDB with the following resources
• For an introduction to the DynamoDB service, read What is DynamoDB? in the Amazon 
DynamoDB Developer Guide.
• Follow the tutorial Using Lambda with API Gateway to see an example of using a Lambda 
function to perform CRUD operations on a DynamoDB table in response to an API request.
• Read Programming with DynamoDB and the AWS SDKs in the Amazon DynamoDB Developer 
Guide to learn more about how to access DynamoDB from within your Lambda function by 
using one of the AWS SDKs.
Amazon RDS
Get started with Amazon RDS with the following resources
• For an introduction to the Amazon RDS service, read What is Amazon Relational Database 
Service (Amazon RDS)? in the Amazon Relational Database Service User Guide.
• Follow the tutorial Using a Lambda function to access an Amazon RDS database in the
Amazon Relational Database Service User Guide.
• Learn more about using Lambda with Amazon RDS by reading the section called “RDS”.
Amazon RDS vs DynamoDB
1496

AWS Lambda
Developer Guide
Process Amazon S3 event notiﬁcations with Lambda
You can use Lambda to process event notiﬁcations from Amazon Simple Storage Service. Amazon 
S3 can send an event to a Lambda function when an object is created or deleted. You conﬁgure 
notiﬁcation settings on a bucket, and grant Amazon S3 permission to invoke a function on the 
function's resource-based permissions policy.
Warning
If your Lambda function uses the same bucket that triggers it, it could cause the function 
to run in a loop. For example, if the bucket triggers a function each time an object is 
uploaded, and the function uploads an object to the bucket, then the function indirectly 
triggers itself. To avoid this, use two buckets, or conﬁgure the trigger to only apply to a 
preﬁx used for incoming objects.
Amazon S3 invokes your function asynchronously with an event that contains details about the 
object. The following example shows an event that Amazon S3 sent when a deployment package 
was uploaded to Amazon S3.
Example Amazon S3 notiﬁcation event
{ 
  "Records": [ 
    { 
      "eventVersion": "2.1", 
      "eventSource": "aws:s3", 
      "awsRegion": "us-east-2", 
      "eventTime": "2019-09-03T19:37:27.192Z", 
      "eventName": "ObjectCreated:Put", 
      "userIdentity": { 
        "principalId": "AWS:AIDAINPONIXQXHT3IKHL2" 
      }, 
      "requestParameters": { 
        "sourceIPAddress": "205.255.255.255" 
      }, 
      "responseElements": { 
        "x-amz-request-id": "D82B88E5F771F645", 
        "x-amz-id-2": 
 "vlR7PnpV2Ce81l0PRw6jlUpck7Jo5ZsQjryTjKlc5aLWGVHPZLj5NeC6qMa0emYBDXOo6QBU0Wo=" 
      }, 
S3
1497

AWS Lambda
Developer Guide
      "s3": { 
        "s3SchemaVersion": "1.0", 
        "configurationId": "828aa6fc-f7b5-4305-8584-487c791949c1", 
        "bucket": { 
          "name": "amzn-s3-demo-bucket", 
          "ownerIdentity": { 
            "principalId": "A3I5XTEXAMAI3E" 
          }, 
          "arn": "arn:aws:s3:::lambda-artifacts-deafc19498e3f2df" 
        }, 
        "object": { 
          "key": "b21b84d653bb07b05b1e6b33684dc11b", 
          "size": 1305107, 
          "eTag": "b21b84d653bb07b05b1e6b33684dc11b", 
          "sequencer": "0C0F6F405D6ED209E1" 
        } 
      } 
    } 
  ]
}
To invoke your function, Amazon S3 needs permission from the function's resource-based policy. 
When you conﬁgure an Amazon S3 trigger in the Lambda console, the console modiﬁes the 
resource-based policy to allow Amazon S3 to invoke the function if the bucket name and account 
ID match. If you conﬁgure the notiﬁcation in Amazon S3, you use the Lambda API to update 
the policy. You can also use the Lambda API to grant permission to another account, or restrict 
permission to a designated alias.
If your function uses the AWS SDK to manage Amazon S3 resources, it also needs Amazon S3 
permissions in its execution role.
Topics
• Tutorial: Using an Amazon S3 trigger to invoke a Lambda function
• Tutorial: Using an Amazon S3 trigger to create thumbnail images
Tutorial: Using an Amazon S3 trigger to invoke a Lambda function
In this tutorial, you use the console to create a Lambda function and conﬁgure a trigger for an 
Amazon Simple Storage Service (Amazon S3) bucket. Every time that you add an object to your 
Amazon S3 bucket, your function runs and outputs the object type to Amazon CloudWatch Logs.
Tutorial: Use an S3 trigger
1498

AWS Lambda
Developer Guide
This tutorial demonstrates how to:
1. Create an Amazon S3 bucket.
2. Create a Lambda function that returns the object type of objects in an Amazon S3 bucket.
3. Conﬁgure a Lambda trigger that invokes your function when objects are uploaded to your 
bucket.
4. Test your function, ﬁrst with a dummy event, and then using the trigger.
By completing these steps, you’ll learn how to conﬁgure a Lambda function to run whenever 
objects are added to or deleted from an Amazon S3 bucket. You can complete this tutorial using 
only the AWS Management Console.
Tutorial: Use an S3 trigger
1499

AWS Lambda
Developer Guide
Create an Amazon S3 bucket
To create an Amazon S3 bucket
1.
Open the Amazon S3 console and select the General purpose buckets page.
2.
Select the AWS Region closest to your geographical location. You can change your region using 
the drop-down list at the top of the screen. Later in the tutorial, you must create your Lambda 
function in the same Region.
3.
Choose Create bucket.
4.
Under General conﬁguration, do the following:
a.
For Bucket type, ensure General purpose is selected.
b.
For Bucket name, enter a globally unique name that meets the Amazon S3 Bucket naming 
rules. Bucket names can contain only lower case letters, numbers, dots (.), and hyphens (-).
5.
Leave all other options set to their default values and choose Create bucket.
Tutorial: Use an S3 trigger
1500

AWS Lambda
Developer Guide
Upload a test object to your bucket
To upload a test object
1.
Open the Buckets page of the Amazon S3 console and choose the bucket you created during 
the previous step.
2.
Choose Upload.
3.
Choose Add ﬁles and select the object that you want to upload. You can select any ﬁle (for 
example, HappyFace.jpg).
4.
Choose Open, then choose Upload.
Later in the tutorial, you’ll test your Lambda function using this object.
Create a permissions policy
Create a permissions policy that allows Lambda to get objects from an Amazon S3 bucket and to 
write to Amazon CloudWatch Logs.
Tutorial: Use an S3 trigger
1501

AWS Lambda
Developer Guide
To create the policy
1.
Open the Policies page of the IAM console.
2.
Choose Create Policy.
3.
Choose the JSON tab, and then paste the following custom policy into the JSON editor.
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "logs:PutLogEvents", 
                "logs:CreateLogGroup", 
                "logs:CreateLogStream" 
            ], 
            "Resource": "arn:aws:logs:*:*:*" 
        }, 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "s3:GetObject" 
            ], 
            "Resource": "arn:aws:s3:::*/*" 
        } 
    ]
}
4.
Choose Next: Tags.
5.
Choose Next: Review.
6.
Under Review policy, for the policy Name, enter s3-trigger-tutorial.
7.
Choose Create policy.
Tutorial: Use an S3 trigger
1502

AWS Lambda
Developer Guide
Create an execution role
An execution role is an AWS Identity and Access Management (IAM) role that grants a Lambda 
function permission to access AWS services and resources. In this step, create an execution role 
using the permissions policy that you created in the previous step.
To create an execution role and attach your custom permissions policy
1.
Open the Roles page of the IAM console.
2.
Choose Create role.
3.
For the type of trusted entity, choose AWS service, then for the use case, choose Lambda.
4.
Choose Next.
5.
In the policy search box, enter s3-trigger-tutorial.
6.
In the search results, select the policy that you created (s3-trigger-tutorial), and then 
choose Next.
7.
Under Role details, for the Role name, enter lambda-s3-trigger-role, then choose
Create role.
Tutorial: Use an S3 trigger
1503

AWS Lambda
Developer Guide
Create the Lambda function
Create a Lambda function in the console using the Python 3.13 runtime.
To create the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Make sure you're working in the same AWS Region you created your Amazon S3 bucket in. You 
can change your Region using the drop-down list at the top of the screen.
3.
Choose Create function.
4.
Choose Author from scratch
5.
Under Basic information, do the following:
a.
For Function name, enter s3-trigger-tutorial
b.
For Runtime, choose Python 3.13.
c.
For Architecture, choose x86_64.
6.
In the Change default execution role tab, do the following:
Tutorial: Use an S3 trigger
1504

AWS Lambda
Developer Guide
a.
Expand the tab, then choose Use an existing role.
b.
Select the lambda-s3-trigger-role you created earlier.
7.
Choose Create function.
Deploy the function code
This tutorial uses the Python 3.13 runtime, but we’ve also provided example code ﬁles for other 
runtimes. You can select the tab in the following box to see the code for the runtime you’re 
interested in.
The Lambda function retrieves the key name of the uploaded object and the name of the bucket 
from the event parameter it receives from Amazon S3. The function then uses the get_object
method from the AWS SDK for Python (Boto3) to retrieve the object's metadata, including the 
content type (MIME type) of the uploaded object.
To deploy the function code
1.
Choose the Python tab in the following box and copy the code.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Tutorial: Use an S3 trigger
1505

AWS Lambda
Developer Guide
Consuming an S3 event with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0 
using System.Threading.Tasks;
using Amazon.Lambda.Core;
using Amazon.S3;
using System;
using Amazon.Lambda.S3Events;
using System.Web;
// Assembly attribute to enable the Lambda function's JSON input to be 
 converted into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJson
namespace S3Integration
{ 
    public class Function 
    { 
        private static AmazonS3Client _s3Client; 
        public Function() : this(null) 
        { 
        } 
        internal Function(AmazonS3Client s3Client) 
        { 
            _s3Client = s3Client ?? new AmazonS3Client(); 
        } 
        public async Task<string> Handler(S3Event evt, ILambdaContext 
 context) 
        { 
            try 
            { 
                if (evt.Records.Count <= 0) 
                { 
                    context.Logger.LogLine("Empty S3 Event received"); 
                    return string.Empty; 
                } 
                var bucket = evt.Records[0].S3.Bucket.Name; 
Tutorial: Use an S3 trigger
1506

AWS Lambda
Developer Guide
                var key = 
 HttpUtility.UrlDecode(evt.Records[0].S3.Object.Key); 
                context.Logger.LogLine($"Request is for {bucket} and {key}"); 
                var objectResult = await _s3Client.GetObjectAsync(bucket, 
 key); 
                context.Logger.LogLine($"Returning {objectResult.Key}"); 
                return objectResult.Key; 
            } 
            catch (Exception e) 
            { 
                context.Logger.LogLine($"Error processing request - 
 {e.Message}"); 
                return string.Empty; 
            } 
        } 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
Tutorial: Use an S3 trigger
1507

AWS Lambda
Developer Guide
 "log" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda" 
 "github.com/aws/aws-sdk-go-v2/config" 
 "github.com/aws/aws-sdk-go-v2/service/s3"
)
func handler(ctx context.Context, s3Event events.S3Event) error { 
 sdkConfig, err := config.LoadDefaultConfig(ctx) 
 if err != nil { 
  log.Printf("failed to load default config: %s", err) 
  return err 
 } 
 s3Client := s3.NewFromConfig(sdkConfig) 
 for _, record := range s3Event.Records { 
  bucket := record.S3.Bucket.Name 
  key := record.S3.Object.URLDecodedKey 
  headOutput, err := s3Client.HeadObject(ctx, &s3.HeadObjectInput{ 
   Bucket: &bucket, 
   Key:    &key, 
  }) 
  if err != nil { 
   log.Printf("error getting head of object %s/%s: %s", bucket, key, err) 
   return err 
  } 
  log.Printf("successfully retrieved %s/%s of type %s", bucket, key, 
 *headOutput.ContentType) 
 } 
 return nil
}
func main() { 
 lambda.Start(handler)
}
Tutorial: Use an S3 trigger
1508

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package example;
import software.amazon.awssdk.services.s3.model.HeadObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadObjectResponse;
import software.amazon.awssdk.services.s3.S3Client;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.S3Event;
import 
 com.amazonaws.services.lambda.runtime.events.models.s3.S3EventNotification.S3EventNo
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
public class Handler implements RequestHandler<S3Event, String> { 
    private static final Logger logger = 
 LoggerFactory.getLogger(Handler.class); 
    @Override 
    public String handleRequest(S3Event s3event, Context context) { 
        try { 
          S3EventNotificationRecord record = s3event.getRecords().get(0); 
          String srcBucket = record.getS3().getBucket().getName(); 
          String srcKey = record.getS3().getObject().getUrlDecodedKey(); 
          S3Client s3Client = S3Client.builder().build(); 
Tutorial: Use an S3 trigger
1509

AWS Lambda
Developer Guide
          HeadObjectResponse headObject = getHeadObject(s3Client, srcBucket, 
 srcKey); 
          logger.info("Successfully retrieved " + srcBucket + "/" + srcKey + 
 " of type " + headObject.contentType()); 
          return "Ok"; 
        } catch (Exception e) { 
          throw new RuntimeException(e); 
        } 
    } 
    private HeadObjectResponse getHeadObject(S3Client s3Client, String 
 bucket, String key) { 
        HeadObjectRequest headObjectRequest = HeadObjectRequest.builder() 
                .bucket(bucket) 
                .key(key) 
                .build(); 
        return s3Client.headObject(headObjectRequest); 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using JavaScript.
import { S3Client, HeadObjectCommand } from "@aws-sdk/client-s3";
const client = new S3Client();
export const handler = async (event, context) => { 
    // Get the object from the event and show its content type 
Tutorial: Use an S3 trigger
1510

AWS Lambda
Developer Guide
    const bucket = event.Records[0].s3.bucket.name; 
    const key = decodeURIComponent(event.Records[0].s3.object.key.replace(/\
+/g, ' ')); 
    try { 
        const { ContentType } = await client.send(new HeadObjectCommand({ 
            Bucket: bucket, 
            Key: key, 
        })); 
        console.log('CONTENT TYPE:', ContentType); 
        return ContentType; 
    } catch (err) { 
        console.log(err); 
        const message = `Error getting object ${key} from bucket ${bucket}. 
 Make sure they exist and your bucket is in the same region as this 
 function.`; 
        console.log(message); 
        throw new Error(message); 
    }
};
Consuming an S3 event with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { S3Event } from 'aws-lambda';
import { S3Client, HeadObjectCommand } from '@aws-sdk/client-s3';
const s3 = new S3Client({ region: process.env.AWS_REGION });
export const handler = async (event: S3Event): Promise<string | undefined> => 
 { 
  // Get the object from the event and show its content type 
  const bucket = event.Records[0].s3.bucket.name; 
  const key = decodeURIComponent(event.Records[0].s3.object.key.replace(/\+/
g, ' ')); 
  const params = { 
    Bucket: bucket, 
    Key: key, 
  }; 
Tutorial: Use an S3 trigger
1511

AWS Lambda
Developer Guide
  try { 
    const { ContentType } = await s3.send(new HeadObjectCommand(params)); 
    console.log('CONTENT TYPE:', ContentType); 
    return ContentType; 
  } catch (err) { 
    console.log(err); 
    const message = `Error getting object ${key} from bucket ${bucket}. Make 
 sure they exist and your bucket is in the same region as this function.`; 
    console.log(message); 
    throw new Error(message); 
  }
};
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using PHP.
<?php
use Bref\Context\Context;
use Bref\Event\S3\S3Event;
use Bref\Event\S3\S3Handler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler extends S3Handler  
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
Tutorial: Use an S3 trigger
1512

AWS Lambda
Developer Guide
    } 
     
    public function handleS3(S3Event $event, Context $context) : void 
    { 
        $this->logger->info("Processing S3 records"); 
        // Get the object from the event and show its content type 
        $records = $event->getRecords(); 
         
        foreach ($records as $record)  
        { 
            $bucket = $record->getBucket()->getName(); 
            $key = urldecode($record->getObject()->getKey()); 
            try { 
                $fileSize = urldecode($record->getObject()->getSize()); 
                echo "File Size: " . $fileSize . "\n"; 
                // TODO: Implement your custom processing logic here 
            } catch (Exception $e) { 
                echo $e->getMessage() . "\n"; 
                echo 'Error getting object ' . $key . ' from bucket ' . 
 $bucket . '. Make sure they exist and your bucket is in the same region as 
 this function.' . "\n"; 
                throw $e; 
            } 
        } 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Tutorial: Use an S3 trigger
1513

AWS Lambda
Developer Guide
Consuming an S3 event with Lambda using Python.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
import json
import urllib.parse
import boto3
print('Loading function')
s3 = boto3.client('s3')
def lambda_handler(event, context): 
    #print("Received event: " + json.dumps(event, indent=2)) 
    # Get the object from the event and show its content type 
    bucket = event['Records'][0]['s3']['bucket']['name'] 
    key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']
['key'], encoding='utf-8') 
    try: 
        response = s3.get_object(Bucket=bucket, Key=key) 
        print("CONTENT TYPE: " + response['ContentType']) 
        return response['ContentType'] 
    except Exception as e: 
        print(e) 
        print('Error getting object {} from bucket {}. Make sure they 
 exist and your bucket is in the same region as this function.'.format(key, 
 bucket)) 
        raise e 
               
Tutorial: Use an S3 trigger
1514

AWS Lambda
Developer Guide
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using Ruby.
require 'json'
require 'uri'
require 'aws-sdk'
puts 'Loading function'
def lambda_handler(event:, context:) 
  s3 = Aws::S3::Client.new(region: 'region') # Your AWS region 
  # puts "Received event: #{JSON.dump(event)}" 
  # Get the object from the event and show its content type 
  bucket = event['Records'][0]['s3']['bucket']['name'] 
  key = URI.decode_www_form_component(event['Records'][0]['s3']['object']
['key'], Encoding::UTF_8) 
  begin 
    response = s3.get_object(bucket: bucket, key: key) 
    puts "CONTENT TYPE: #{response.content_type}" 
    return response.content_type 
  rescue StandardError => e 
    puts e.message 
    puts "Error getting object #{key} from bucket #{bucket}. Make sure they 
 exist and your bucket is in the same region as this function." 
    raise e 
  end
end
Tutorial: Use an S3 trigger
1515

AWS Lambda
Developer Guide
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Consuming an S3 event with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::event::s3::S3Event;
use aws_sdk_s3::{Client};
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
/// Main function
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        .with_target(false) 
        .without_time() 
        .init(); 
    // Initialize the AWS SDK for Rust 
    let config = aws_config::load_from_env().await; 
    let s3_client = Client::new(&config); 
    let res = run(service_fn(|request: LambdaEvent<S3Event>| { 
        function_handler(&s3_client, request) 
    })).await; 
    res
}
async fn function_handler( 
    s3_client: &Client, 
Tutorial: Use an S3 trigger
1516

AWS Lambda
Developer Guide
    evt: LambdaEvent<S3Event>
) -> Result<(), Error> { 
    tracing::info!(records = ?evt.payload.records.len(), "Received request 
 from SQS"); 
    if evt.payload.records.len() == 0 { 
        tracing::info!("Empty S3 event received"); 
    } 
    let bucket = 
 evt.payload.records[0].s3.bucket.name.as_ref().expect("Bucket name to 
 exist"); 
    let key = evt.payload.records[0].s3.object.key.as_ref().expect("Object 
 key to exist"); 
    tracing::info!("Request is for {} and object {}", bucket, key); 
    let s3_get_object_result = s3_client 
        .get_object() 
        .bucket(bucket) 
        .key(key) 
        .send() 
        .await; 
    match s3_get_object_result { 
        Ok(_) => tracing::info!("S3 Get Object success, the s3GetObjectResult 
 contains a 'body' property of type ByteStream"), 
        Err(_) => tracing::info!("Failure with S3 Get Object request") 
    } 
    Ok(())
}
2.
In the Code source pane on the Lambda console, paste the code into the code editor, replacing 
the code that Lambda created.
3.
In the DEPLOY section, choose Deploy to update your function's code:
Tutorial: Use an S3 trigger
1517

AWS Lambda
Developer Guide
Create the Amazon S3 trigger
To create the Amazon S3 trigger
1.
In the Function overview pane, choose Add trigger.
2.
Select S3.
3.
Under Bucket, select the bucket you created earlier in the tutorial.
Tutorial: Use an S3 trigger
1518

AWS Lambda
Developer Guide
4.
Under Event types, be sure that All object create events is selected.
5.
Under Recursive invocation, select the check box to acknowledge that using the same Amazon 
S3 bucket for input and output is not recommended.
6.
Choose Add.
Note
When you create an Amazon S3 trigger for a Lambda function using the Lambda console, 
Amazon S3 conﬁgures an event notiﬁcation on the bucket you specify. Before conﬁguring 
this event notiﬁcation, Amazon S3 performs a series of checks to conﬁrm that the event 
destination exists and has the required IAM policies. Amazon S3 also performs these tests 
on any other event notiﬁcations conﬁgured for that bucket.
Because of this check, if the bucket has previously conﬁgured event destinations for 
resources that no longer exist, or for resources that don't have the required permissions 
policies, Amazon S3 won't be able to create the new event notiﬁcation. You'll see the 
following error message indicating that your trigger couldn't be created:
An error occurred when creating the trigger: Unable to validate the following 
 destination configurations.
You can see this error if you previously conﬁgured a trigger for another Lambda function 
using the same bucket, and you have since deleted the function or modiﬁed its permissions 
policies.
Test your Lambda function with a dummy event
Tutorial: Use an S3 trigger
1519

AWS Lambda
Developer Guide
To test the Lambda function with a dummy event
1.
In the Lambda console page for your function, choose the Test tab.
2.
For Event name, enter MyTestEvent.
3.
In the Event JSON, paste the following test event. Be sure to replace these values:
• Replace us-east-1 with the region you created your Amazon S3 bucket in.
• Replace both instances of amzn-s3-demo-bucket with the name of your own Amazon S3 
bucket.
• Replace test%2FKey with the name of the test object you uploaded to your bucket earlier 
(for example, HappyFace.jpg).
{ 
  "Records": [ 
    { 
      "eventVersion": "2.0", 
      "eventSource": "aws:s3", 
      "awsRegion": "us-east-1", 
      "eventTime": "1970-01-01T00:00:00.000Z", 
      "eventName": "ObjectCreated:Put", 
      "userIdentity": { 
        "principalId": "EXAMPLE" 
      }, 
      "requestParameters": { 
        "sourceIPAddress": "127.0.0.1" 
      }, 
      "responseElements": { 
        "x-amz-request-id": "EXAMPLE123456789", 
        "x-amz-id-2": "EXAMPLE123/5678abcdefghijklambdaisawesome/
mnopqrstuvwxyzABCDEFGH" 
      }, 
      "s3": { 
        "s3SchemaVersion": "1.0", 
Tutorial: Use an S3 trigger
1520

AWS Lambda
Developer Guide
        "configurationId": "testConfigRule", 
        "bucket": { 
          "name": "amzn-s3-demo-bucket", 
          "ownerIdentity": { 
            "principalId": "EXAMPLE" 
          }, 
          "arn": "arn:aws:s3:::amzn-s3-demo-bucket" 
        }, 
        "object": { 
          "key": "test%2Fkey", 
          "size": 1024, 
          "eTag": "0123456789abcdef0123456789abcdef", 
          "sequencer": "0A1B2C3D4E5F678901" 
        } 
      } 
    } 
  ]
}
4.
Choose Save.
5.
Choose Test.
6.
If your function runs successfully, you’ll see output similar to the following in the Execution 
results tab.
Response
"image/jpeg"
Function Logs
START RequestId: 12b3cae7-5f4e-415e-93e6-416b8f8b66e6 Version: $LATEST
2021-02-18T21:40:59.280Z    12b3cae7-5f4e-415e-93e6-416b8f8b66e6    INFO    INPUT 
 BUCKET AND KEY:  { Bucket: 'amzn-s3-demo-bucket', Key: 'HappyFace.jpg' }
2021-02-18T21:41:00.215Z    12b3cae7-5f4e-415e-93e6-416b8f8b66e6    INFO    CONTENT 
 TYPE: image/jpeg
END RequestId: 12b3cae7-5f4e-415e-93e6-416b8f8b66e6
REPORT RequestId: 12b3cae7-5f4e-415e-93e6-416b8f8b66e6    Duration: 976.25 ms    
 Billed Duration: 977 ms    Memory Size: 128 MB    Max Memory Used: 90 MB    Init 
 Duration: 430.47 ms         
Request ID
12b3cae7-5f4e-415e-93e6-416b8f8b66e6
Tutorial: Use an S3 trigger
1521

AWS Lambda
Developer Guide
Test the Lambda function with the Amazon S3 trigger
To test your function with the conﬁgured trigger, upload an object to your Amazon S3 bucket using 
the console. To verify that your Lambda function ran as expected, use CloudWatch Logs to view 
your function’s output.
To upload an object to your Amazon S3 bucket
1.
Open the Buckets page of the Amazon S3 console and choose the bucket that you created 
earlier.
2.
Choose Upload.
3.
Choose Add ﬁles and use the ﬁle selector to choose an object you want to upload. This object 
can be any ﬁle you choose.
4.
Choose Open, then choose Upload.
To verify the function invocation using CloudWatch Logs
1.
Open the CloudWatch console.
2.
Make sure you're working in the same AWS Region you created your Lambda function in. You 
can change your Region using the drop-down list at the top of the screen.
Tutorial: Use an S3 trigger
1522

AWS Lambda
Developer Guide
3.
Choose Logs, then choose Log groups.
4.
Choose the log group for your function (/aws/lambda/s3-trigger-tutorial).
5.
Under Log streams, choose the most recent log stream.
6.
If your function was invoked correctly in response to your Amazon S3 trigger, you’ll see output 
similar to the following. The CONTENT TYPE you see depends on the type of ﬁle you uploaded 
to your bucket.
2022-05-09T23:17:28.702Z 0cae7f5a-b0af-4c73-8563-a3430333cc10 INFO CONTENT 
 TYPE: image/jpeg
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the execution role
1.
Open the Roles page of the IAM console.
Tutorial: Use an S3 trigger
1523

AWS Lambda
Developer Guide
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the S3 bucket
1.
Open the Amazon S3 console.
2.
Select the bucket you created.
3.
Choose Delete.
4.
Enter the name of the bucket in the text input ﬁeld.
5.
Choose Delete bucket.
Next steps
In Tutorial: Using an Amazon S3 trigger to create thumbnail images, the Amazon S3 trigger invokes 
a function that creates a thumbnail image for each image ﬁle that is uploaded to a bucket. This 
tutorial requires a moderate level of AWS and Lambda domain knowledge. It demonstrates how 
to create resources using the AWS Command Line Interface (AWS CLI) and how to create a .zip ﬁle 
archive deployment package for the function and its dependencies.
Tutorial: Using an Amazon S3 trigger to create thumbnail images
In this tutorial, you create and conﬁgure a Lambda function that resizes images added to an 
Amazon Simple Storage Service (Amazon S3) bucket. When you add an image ﬁle to your bucket, 
Amazon S3 invokes your Lambda function. The function then creates a thumbnail version of the 
image and outputs it to a diﬀerent Amazon S3 bucket.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1524

AWS Lambda
Developer Guide
To complete this tutorial, you carry out the following steps:
1. Create source and destination Amazon S3 buckets and upload a sample image.
2. Create a Lambda function that resizes an image and outputs a thumbnail to an Amazon S3 
bucket.
3. Conﬁgure a Lambda trigger that invokes your function when objects are uploaded to your source 
bucket.
4. Test your function, ﬁrst with a dummy event, and then by uploading an image to your source 
bucket.
By completing these steps, you’ll learn how to use Lambda to carry out a ﬁle processing task on 
objects added to an Amazon S3 bucket. You can complete this tutorial using the AWS Command 
Line Interface (AWS CLI) or the AWS Management Console.
If you're looking for a simpler example to learn how to conﬁgure an Amazon S3 trigger for Lambda, 
you can try Tutorial: Using an Amazon S3 trigger to invoke a Lambda function.
Topics
• Prerequisites
• Create two Amazon S3 buckets
• Upload a test image to your source bucket
• Create a permissions policy
• Create an execution role
Tutorial: Use an Amazon S3 trigger to create thumbnails
1525

AWS Lambda
Developer Guide
• Create the function deployment package
• Create the Lambda function
• Conﬁgure Amazon S3 to invoke the function
• Test your Lambda function with a dummy event
• Test your function using the Amazon S3 trigger
• Clean up your resources
Prerequisites
If you want to use the AWS CLI to complete the tutorial, install the latest version of the AWS 
Command Line Interface.
For your Lambda function code, you can use Python or Node.js. Install the language support tools 
and a package manager for the language that you want to use.
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1526

AWS Lambda
Developer Guide
Create two Amazon S3 buckets
First create two Amazon S3 buckets. The ﬁrst bucket is the source bucket you will upload your 
images to. The second bucket is used by Lambda to save the resized thumbnail when you invoke 
your function.
AWS Management Console
To create the Amazon S3 buckets (console)
1.
Open the Amazon S3 console and select the General purpose buckets page.
2.
Select the AWS Region closest to your geographical location. You can change your region 
using the drop-down list at the top of the screen. Later in the tutorial, you must create your 
Lambda function in the same Region.
3.
Choose Create bucket.
4.
Under General conﬁguration, do the following:
a.
For Bucket type, ensure General purpose is selected.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1527

AWS Lambda
Developer Guide
b.
For Bucket name, enter a globally unique name that meets the Amazon S3 Bucket 
naming rules. Bucket names can contain only lower case letters, numbers, dots (.), and 
hyphens (-).
5.
Leave all other options set to their default values and choose Create bucket.
6.
Repeat steps 1 to 5 to create your destination bucket. For Bucket name, enter amzn-s3-
demo-source-bucket-resized, where amzn-s3-demo-source-bucket is the name of 
the source bucket you just created.
AWS CLI
To create the Amazon S3 buckets (AWS CLI)
1.
Run the following CLI command to create your source bucket. The name you choose for 
your bucket must be globally unique and follow the Amazon S3 Bucket naming rules. 
Names can only contain lower case letters, numbers, dots (.), and hyphens (-). For region
and LocationConstraint, choose the AWS Region closest to your geographical location.
aws s3api create-bucket --bucket amzn-s3-demo-source-bucket --region us-east-1 \
--create-bucket-configuration LocationConstraint=us-east-1
Later in the tutorial, you must create your Lambda function in the same AWS Region as 
your source bucket, so make a note of the region you chose.
2.
Run the following command to create your destination bucket. For the bucket name, 
you must use amzn-s3-demo-source-bucket-resized, where amzn-s3-demo-
source-bucket is the name of the source bucket you created in step 1. For region and
LocationConstraint, choose the same AWS Region you used to create your source 
bucket.
aws s3api create-bucket --bucket amzn-s3-demo-source-bucket-resized --region us-
east-1 \
--create-bucket-configuration LocationConstraint=us-east-1
Tutorial: Use an Amazon S3 trigger to create thumbnails
1528

AWS Lambda
Developer Guide
Upload a test image to your source bucket
Later in the tutorial, you’ll test your Lambda function by invoking it using the AWS CLI or the 
Lambda console. To conﬁrm that your function is operating correctly, your source bucket needs to 
contain a test image. This image can be any JPG or PNG ﬁle you choose.
AWS Management Console
To upload a test image to your source bucket (console)
1.
Open the Buckets page of the Amazon S3 console.
2.
Select the source bucket you created in the previous step.
3.
Choose Upload.
4.
Choose Add ﬁles and use the ﬁle selector to choose the object you want to upload.
5.
Choose Open, then choose Upload.
AWS CLI
To upload a test image to your source bucket (AWS CLI)
•
From the directory containing the image you want to upload, run the following CLI 
command. Replace the --bucket parameter with the name of your source bucket. For the
--key and --body parameters, use the ﬁlename of your test image.
aws s3api put-object --bucket amzn-s3-demo-source-bucket --key HappyFace.jpg --
body ./HappyFace.jpg
Tutorial: Use an Amazon S3 trigger to create thumbnails
1529

AWS Lambda
Developer Guide
Create a permissions policy
The ﬁrst step in creating your Lambda function is to create a permissions policy. This policy gives 
your function the permissions it needs to access other AWS resources. For this tutorial, the policy 
gives Lambda read and write permissions for Amazon S3 buckets and allows it to write to Amazon 
CloudWatch Logs.
AWS Management Console
To create the policy (console)
1.
Open the Policies page of the AWS Identity and Access Management (IAM) console.
2.
Choose Create policy.
3.
Choose the JSON tab, and then paste the following custom policy into the JSON editor.
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "logs:PutLogEvents", 
                "logs:CreateLogGroup", 
                "logs:CreateLogStream" 
            ], 
            "Resource": "arn:aws:logs:*:*:*" 
        }, 
        { 
            "Effect": "Allow", 
            "Action": [ 
Tutorial: Use an Amazon S3 trigger to create thumbnails
1530

AWS Lambda
Developer Guide
                "s3:GetObject" 
            ], 
            "Resource": "arn:aws:s3:::*/*" 
        }, 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "s3:PutObject" 
            ], 
            "Resource": "arn:aws:s3:::*/*" 
        } 
    ]
}
4.
Choose Next.
5.
Under Policy details, for Policy name, enter LambdaS3Policy.
6.
Choose Create policy.
AWS CLI
To create the policy (AWS CLI)
1.
Save the following JSON in a ﬁle named policy.json.
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "logs:PutLogEvents", 
                "logs:CreateLogGroup", 
                "logs:CreateLogStream" 
            ], 
            "Resource": "arn:aws:logs:*:*:*" 
        }, 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "s3:GetObject" 
            ], 
Tutorial: Use an Amazon S3 trigger to create thumbnails
1531

AWS Lambda
Developer Guide
            "Resource": "arn:aws:s3:::*/*" 
        }, 
        { 
            "Effect": "Allow", 
            "Action": [ 
                "s3:PutObject" 
            ], 
            "Resource": "arn:aws:s3:::*/*" 
        } 
    ]
}
2.
From the directory you saved the JSON policy document in, run the following CLI 
command.
aws iam create-policy --policy-name LambdaS3Policy --policy-document file://
policy.json
Create an execution role
An execution role is an IAM role that grants a Lambda function permission to access AWS services 
and resources. To give your function read and write access to an Amazon S3 bucket, you attach the 
permissions policy you created in the previous step.
AWS Management Console
To create an execution role and attach your permissions policy (console)
1.
Open the Roles page of the (IAM) console.
2.
Choose Create role.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1532

AWS Lambda
Developer Guide
3.
For Trusted entity type, select AWS service, and for Use case, select Lambda.
4.
Choose Next.
5.
Add the permissions policy you created in the previous step by doing the following:
a.
In the policy search box, enter LambdaS3Policy.
b.
In the search results, select the check box for LambdaS3Policy.
c.
Choose Next.
6.
Under Role details, for the Role name enter LambdaS3Role.
7.
Choose Create role.
AWS CLI
To create an execution role and attach your permissions policy (AWS CLI)
1.
Save the following JSON in a ﬁle named trust-policy.json. This trust policy 
allows Lambda to use the role’s permissions by giving the service principal
lambda.amazonaws.com permission to call the AWS Security Token Service (AWS STS)
AssumeRole action.
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Effect": "Allow", 
      "Principal": { 
        "Service": "lambda.amazonaws.com" 
      }, 
      "Action": "sts:AssumeRole" 
    } 
  ]
}
2.
From the directory you saved the JSON trust policy document in, run the following CLI 
command to create the execution role.
aws iam create-role --role-name LambdaS3Role --assume-role-policy-document 
 file://trust-policy.json
Tutorial: Use an Amazon S3 trigger to create thumbnails
1533

AWS Lambda
Developer Guide
3.
To attach the permissions policy you created in the previous step, run the following CLI 
command. Replace the AWS account number in the policy’s ARN with your own account 
number.
aws iam attach-role-policy --role-name LambdaS3Role --policy-arn 
 arn:aws:iam::123456789012:policy/LambdaS3Policy
Create the function deployment package
To create your function, you create a deployment package containing your function code and its 
dependencies. For this CreateThumbnail function, your function code uses a separate library 
for the image resizing. Follow the instructions for your chosen language to create a deployment 
package containing the required library.
Node.js
To create the deployment package (Node.js)
1.
Create a directory named lambda-s3 for your function code and dependencies and 
navigate into it.
mkdir lambda-s3
cd lambda-s3
2.
Create a new Node.js project with npm. To accept the default options provided in the 
interactive experience, press Enter.
npm init
Tutorial: Use an Amazon S3 trigger to create thumbnails
1534

AWS Lambda
Developer Guide
3.
Save the following function code in a ﬁle named index.mjs. Make sure to replace us-
east-1 with the AWS Region in which you created your own source and destination 
buckets.
// dependencies
import { S3Client, GetObjectCommand, PutObjectCommand } from '@aws-sdk/client-
s3';
import { Readable } from 'stream';
import sharp from 'sharp';
import util from 'util';
// create S3 client
const s3 = new S3Client({region: 'us-east-1'});
// define the handler function
export const handler = async (event, context) => {
// Read options from the event parameter and get the source bucket
console.log("Reading options from event:\n", util.inspect(event, {depth: 5})); 
  const srcBucket = event.Records[0].s3.bucket.name; 
   
// Object key may have spaces or unicode non-ASCII characters
const srcKey    = decodeURIComponent(event.Records[0].s3.object.key.replace(/\+/
g, " "));
const dstBucket = srcBucket + "-resized";
const dstKey    = "resized-" + srcKey;
// Infer the image type from the file suffix
const typeMatch = srcKey.match(/\.([^.]*)$/);
if (!typeMatch) { 
  console.log("Could not determine the image type."); 
  return;
}
// Check that the image type is supported
const imageType = typeMatch[1].toLowerCase();
if (imageType != "jpg" && imageType != "png") { 
  console.log(`Unsupported image type: ${imageType}`); 
  return;
}
Tutorial: Use an Amazon S3 trigger to create thumbnails
1535

AWS Lambda
Developer Guide
// Get the image from the source bucket. GetObjectCommand returns a stream.
try { 
  const params = { 
    Bucket: srcBucket, 
    Key: srcKey 
  }; 
  var response = await s3.send(new GetObjectCommand(params)); 
  var stream = response.Body; 
   
// Convert stream to buffer to pass to sharp resize function. 
  if (stream instanceof Readable) { 
    var content_buffer = Buffer.concat(await stream.toArray()); 
     
  } else { 
    throw new Error('Unknown object stream type'); 
  }
} catch (error) { 
  console.log(error); 
  return;
} 
   
// set thumbnail width. Resize will set the height automatically to maintain 
 aspect ratio.
const width  = 200;
// Use the sharp module to resize the image and save in a buffer.
try {     
  var output_buffer = await sharp(content_buffer).resize(width).toBuffer();
} catch (error) { 
  console.log(error); 
  return;
}
// Upload the thumbnail image to the destination bucket
try { 
  const destparams = { 
    Bucket: dstBucket, 
    Key: dstKey, 
    Body: output_buffer, 
Tutorial: Use an Amazon S3 trigger to create thumbnails
1536

AWS Lambda
Developer Guide
    ContentType: "image" 
  }; 
  const putResult = await s3.send(new PutObjectCommand(destparams)); 
  } catch (error) { 
    console.log(error); 
    return; 
  } 
  console.log('Successfully resized ' + srcBucket + '/' + srcKey + 
    ' and uploaded to ' + dstBucket + '/' + dstKey); 
  };
4.
In your lambda-s3 directory, install the sharp library using npm. Note that the latest 
version of sharp (0.33) isn't compatible with Lambda. Install version 0.32.6 to complete this 
tutorial.
npm install sharp@0.32.6
The npm install command creates a node_modules directory for your modules. After 
this step, your directory structure should look like the following.
lambda-s3
|- index.mjs
|- node_modules
|  |- base64js
|  |- bl
|  |- buffer
...
|- package-lock.json
|- package.json
5.
Create a .zip deployment package containing your function code and its dependencies. In 
MacOS and Linux, run the following command.
zip -r function.zip .
In Windows, use your preferred zip utility to create a .zip ﬁle. Ensure that your index.mjs,
package.json, and package-lock.json ﬁles and your node_modules directory are all 
at the root of your .zip ﬁle.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1537

AWS Lambda
Developer Guide
Python
To create the deployment package (Python)
1.
Save the example code as a ﬁle named lambda_function.py.
import boto3
import os
import sys
import uuid
from urllib.parse import unquote_plus
from PIL import Image
import PIL.Image 
             
s3_client = boto3.client('s3') 
             
def resize_image(image_path, resized_path): 
  with Image.open(image_path) as image: 
    image.thumbnail(tuple(x / 2 for x in image.size)) 
    image.save(resized_path) 
             
def lambda_handler(event, context): 
  for record in event['Records']: 
    bucket = record['s3']['bucket']['name'] 
    key = unquote_plus(record['s3']['object']['key']) 
    tmpkey = key.replace('/', '') 
    download_path = '/tmp/{}{}'.format(uuid.uuid4(), tmpkey) 
    upload_path = '/tmp/resized-{}'.format(tmpkey) 
    s3_client.download_file(bucket, key, download_path) 
    resize_image(download_path, upload_path) 
    s3_client.upload_file(upload_path, '{}-resized'.format(bucket), 'resized-
{}'.format(key))
2.
In the same directory in which you created your lambda_function.py ﬁle, create a new 
directory named package and install the Pillow (PIL) library and the AWS SDK for Python 
(Boto3). Although the Lambda Python runtime includes a version of the Boto3 SDK, we 
recommend that you add all of your function's dependencies to your deployment package, 
even if they are included in the runtime. For more information, see Runtime dependencies 
in Python.
mkdir package
pip install \
Tutorial: Use an Amazon S3 trigger to create thumbnails
1538

AWS Lambda
Developer Guide
--platform manylinux2014_x86_64 \
--target=package \
--implementation cp \
--python-version 3.12 \
--only-binary=:all: --upgrade \
pillow boto3
The Pillow library contains C/C++ code. By using the --platform 
manylinux_2014_x86_64 and --only-binary=:all: options, pip will download and 
install a version of Pillow that contains pre-compiled binaries compatible with the Amazon 
Linux 2 operating system. This ensures that your deployment package will work in the 
Lambda execution environment, regardless of the operating system and architecture of 
your local build machine.
3.
Create a .zip ﬁle containing your application code and the Pillow and Boto3 libraries. In 
Linux or MacOS, run the following commands from your command line interface.
cd package
zip -r ../lambda_function.zip .
cd ..
zip lambda_function.zip lambda_function.py
In Windows, use your preferred zip tool to create the lambda_function.zip ﬁle. Make 
sure that your lambda_function.py ﬁle and the folders containing your dependencies 
are all at the root of the .zip ﬁle.
You can also create your deployment package using a Python virtual environment. See Working 
with .zip ﬁle archives for Python Lambda functions
Tutorial: Use an Amazon S3 trigger to create thumbnails
1539

AWS Lambda
Developer Guide
Create the Lambda function
You can create your Lambda function using either the AWS CLI or the Lambda console. Follow the 
instructions for your chosen language to create the function.
AWS Management Console
To create the function (console)
To create your Lambda function using the console, you ﬁrst create a basic function containing 
some ‘Hello world’ code. You then replace this code with your own function code by uploading 
the.zip or JAR ﬁle you created in the previous step.
1.
Open the Functions page of the Lambda console.
2.
Make sure you're working in the same AWS Region you created your Amazon S3 bucket in. 
You can change your region using the drop-down list at the top of the screen.
3.
Choose Create function.
4.
Choose Author from scratch.
5.
Under Basic information, do the following:
Tutorial: Use an Amazon S3 trigger to create thumbnails
1540

AWS Lambda
Developer Guide
a.
For Function name, enter CreateThumbnail.
b.
For Runtime, choose either Node.js 22.x or Python 3.12 according to the language you 
chose for your function.
c.
For Architecture, choose x86_64.
6.
In the Change default execution role tab, do the following:
a.
Expand the tab, then choose Use an existing role.
b.
Select the LambdaS3Role you created earlier.
7.
Choose Create function.
To upload the function code (console)
1.
In the Code source pane, choose Upload from.
2.
Choose .zip ﬁle.
3.
Choose Upload.
4.
In the ﬁle selector, select your .zip ﬁle and choose Open.
5.
Choose Save.
AWS CLI
To create the function (AWS CLI)
•
Run the CLI command for the language you chose. For the role parameter, make sure to 
replace 123456789012 with your own AWS account ID. For the region parameter, replace
us-east-1 with the region you created your Amazon S3 buckets in.
• For Node.js, run the following command from the directory containing your
function.zip ﬁle.
aws lambda create-function --function-name CreateThumbnail \
--zip-file fileb://function.zip --handler index.handler --runtime nodejs22.x \
--timeout 10 --memory-size 1024 \
--role arn:aws:iam::123456789012:role/LambdaS3Role --region us-east-1
• For Python, run the following command from the directory containing your
lambda_function.zip ﬁle.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1541

AWS Lambda
Developer Guide
aws lambda create-function --function-name CreateThumbnail \
--zip-file fileb://lambda_function.zip --handler 
 lambda_function.lambda_handler \
--runtime python3.13 --timeout 10 --memory-size 1024 \
--role arn:aws:iam::123456789012:role/LambdaS3Role --region us-east-1
Conﬁgure Amazon S3 to invoke the function
For your Lambda function to run when you upload an image to your source bucket, you need to 
conﬁgure a trigger for your function. You can conﬁgure the Amazon S3 trigger using either the 
console or the AWS CLI.
Important
This procedure conﬁgures the Amazon S3 bucket to invoke your function every time that an 
object is created in the bucket. Be sure to conﬁgure this only on the source bucket. If your 
Lambda function creates objects in the same bucket that invokes it, your function can be
invoked continuously in a loop. This can result in un expected charges being billed to your 
AWS account.
AWS Management Console
To conﬁgure the Amazon S3 trigger (console)
1.
Open the Functions page of the Lambda console and choose your function 
(CreateThumbnail).
Tutorial: Use an Amazon S3 trigger to create thumbnails
1542

AWS Lambda
Developer Guide
2.
Choose Add trigger.
3.
Select S3.
4.
Under Bucket, select your source bucket.
5.
Under Event types, select All object create events.
6.
Under Recursive invocation, select the check box to acknowledge that using the same 
Amazon S3 bucket for input and output is not recommended. You can learn more about 
recursive invocation patterns in Lambda by reading Recursive patterns that cause run-away 
Lambda functions in Serverless Land.
7.
Choose Add.
When you create a trigger using the Lambda console, Lambda automatically creates a
resource based policy to give the service you select permission to invoke your function.
AWS CLI
To conﬁgure the Amazon S3 trigger (AWS CLI)
1.
For your Amazon S3 source bucket to invoke your function when you add an image ﬁle, 
you ﬁrst need to conﬁgure permissions for your function using a resource based policy. 
A resource-based policy statement gives other AWS services permission to invoke your 
function. To give Amazon S3 permission to invoke your function, run the following CLI 
command. Be sure to replace the source-account parameter with your own AWS account 
ID and to use your own source bucket name.
aws lambda add-permission --function-name CreateThumbnail \
--principal s3.amazonaws.com --statement-id s3invoke --action 
 "lambda:InvokeFunction" \
--source-arn arn:aws:s3:::amzn-s3-demo-source-bucket \
--source-account 123456789012
The policy you deﬁne with this command allows Amazon S3 to invoke your function only 
when an action takes place on your source bucket.
Note
Although Amazon S3 bucket names are globally unique, when using resource-based 
policies it is best practice to specify that the bucket must belong to your account. 
Tutorial: Use an Amazon S3 trigger to create thumbnails
1543

AWS Lambda
Developer Guide
This is because if you delete a bucket, it is possible for another AWS account to 
create a bucket with the same Amazon Resource Name (ARN).
2.
Save the following JSON in a ﬁle named notification.json. When applied to your 
source bucket, this JSON conﬁgures the bucket to send a notiﬁcation to your Lambda 
function every time a new object is added. Replace the AWS account number and AWS 
Region in the Lambda function ARN with your own account number and region.
{
"LambdaFunctionConfigurations": [ 
    { 
      "Id": "CreateThumbnailEventConfiguration", 
      "LambdaFunctionArn": "arn:aws:lambda:us-
east-1:123456789012:function:CreateThumbnail", 
      "Events": [ "s3:ObjectCreated:Put" ] 
    } 
  ]
}
3.
Run the following CLI command to apply the notiﬁcation settings in the JSON ﬁle you 
created to your source bucket. Replace amzn-s3-demo-source-bucket with the name of 
your own source bucket.
aws s3api put-bucket-notification-configuration --bucket amzn-s3-demo-source-
bucket \
--notification-configuration file://notification.json
To learn more about the put-bucket-notification-configuration command and 
the notification-configuration option, see put-bucket-notiﬁcation-conﬁguration in 
the AWS CLI Command Reference.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1544

AWS Lambda
Developer Guide
Test your Lambda function with a dummy event
Before you test your whole setup by adding an image ﬁle to your Amazon S3 source bucket, you 
test that your Lambda function is working correctly by invoking it with a dummy event. An event in 
Lambda is a JSON-formatted document that contains data for your function to process. When your 
function is invoked by Amazon S3, the event sent to your function contains information such as the 
bucket name, bucket ARN, and object key.
AWS Management Console
To test your Lambda function with a dummy event (console)
1.
Open the Functions page of the Lambda console and choose your function 
(CreateThumbnail).
2.
Choose the Test tab.
3.
To create your test event, in the Test event pane, do the following:
a.
Under Test event action, select Create new event.
b.
For Event name, enter myTestEvent.
c.
For Template, select S3 Put.
d.
Replace the values for the following parameters with your own values.
• For awsRegion, replace us-east-1 with the AWS Region you created your Amazon 
S3 buckets in.
• For name, replace amzn-s3-demo-bucket with the name of your own Amazon S3 
source bucket.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1545

AWS Lambda
Developer Guide
• For key, replace test%2Fkey with the ﬁlename of the test object you uploaded to 
your source bucket in the step Upload a test image to your source bucket.
{ 
  "Records": [ 
    { 
      "eventVersion": "2.0", 
      "eventSource": "aws:s3", 
      "awsRegion": "us-east-1", 
      "eventTime": "1970-01-01T00:00:00.000Z", 
      "eventName": "ObjectCreated:Put", 
      "userIdentity": { 
        "principalId": "EXAMPLE" 
      }, 
      "requestParameters": { 
        "sourceIPAddress": "127.0.0.1" 
      }, 
      "responseElements": { 
        "x-amz-request-id": "EXAMPLE123456789", 
        "x-amz-id-2": "EXAMPLE123/5678abcdefghijklambdaisawesome/
mnopqrstuvwxyzABCDEFGH" 
      }, 
      "s3": { 
        "s3SchemaVersion": "1.0", 
        "configurationId": "testConfigRule", 
        "bucket": { 
          "name": "amzn-s3-demo-bucket", 
          "ownerIdentity": { 
            "principalId": "EXAMPLE" 
          }, 
          "arn": "arn:aws:s3:::amzn-s3-demo-bucket" 
        }, 
        "object": { 
          "key": "test%2Fkey", 
          "size": 1024, 
          "eTag": "0123456789abcdef0123456789abcdef", 
          "sequencer": "0A1B2C3D4E5F678901" 
        } 
      } 
    } 
  ]
}
Tutorial: Use an Amazon S3 trigger to create thumbnails
1546

AWS Lambda
Developer Guide
e.
Choose Save.
4.
In the Test event pane, choose Test.
5.
To check the your function has created a resized verison of your image and stored it in your 
target Amazon S3 bucket, do the following:
a.
Open the Buckets page of the Amazon S3 console.
b.
Choose your target bucket and conﬁrm that your resized ﬁle is listed in the Objects
pane.
AWS CLI
To test your Lambda function with a dummy event (AWS CLI)
1.
Save the following JSON in a ﬁle named dummyS3Event.json. Replace the values for the 
following parameters with your own values:
• For awsRegion, replace us-east-1 with the AWS Region you created your Amazon S3 
buckets in.
• For name, replace amzn-s3-demo-bucket with the name of your own Amazon S3 
source bucket.
• For key, replace test%2Fkey with the ﬁlename of the test object you uploaded to your 
source bucket in the step Upload a test image to your source bucket.
{ 
  "Records": [ 
    { 
      "eventVersion": "2.0", 
      "eventSource": "aws:s3", 
      "awsRegion": "us-east-1", 
      "eventTime": "1970-01-01T00:00:00.000Z", 
      "eventName": "ObjectCreated:Put", 
      "userIdentity": { 
        "principalId": "EXAMPLE" 
      }, 
      "requestParameters": { 
        "sourceIPAddress": "127.0.0.1" 
      }, 
      "responseElements": { 
Tutorial: Use an Amazon S3 trigger to create thumbnails
1547

AWS Lambda
Developer Guide
        "x-amz-request-id": "EXAMPLE123456789", 
        "x-amz-id-2": "EXAMPLE123/5678abcdefghijklambdaisawesome/
mnopqrstuvwxyzABCDEFGH" 
      }, 
      "s3": { 
        "s3SchemaVersion": "1.0", 
        "configurationId": "testConfigRule", 
        "bucket": { 
          "name": "amzn-s3-demo-bucket", 
          "ownerIdentity": { 
            "principalId": "EXAMPLE" 
          }, 
          "arn": "arn:aws:s3:::amzn-s3-demo-bucket" 
        }, 
        "object": { 
          "key": "test%2Fkey", 
          "size": 1024, 
          "eTag": "0123456789abcdef0123456789abcdef", 
          "sequencer": "0A1B2C3D4E5F678901" 
        } 
      } 
    } 
  ]
}
2.
From the directory you saved your dummyS3Event.json ﬁle in, invoke the function 
by running the following CLI command. This command invokes your Lambda function 
synchronously by specifying RequestResponse as the value of the invocation-type 
parameter. To learn more about synchronous and asynchronous invocation, see Invoking 
Lambda functions.
aws lambda invoke --function-name CreateThumbnail \
--invocation-type RequestResponse --cli-binary-format raw-in-base64-out \
--payload file://dummyS3Event.json outputfile.txt
The cli-binary-format option is required if you are using version 2 of the AWS CLI. To make 
this the default setting, run aws configure set cli-binary-format raw-in-
base64-out. For more information, see AWS CLI supported global command line options.
3.
Verify that your function has created a thumbnail version of your image and saved it to 
your target Amazon S3 bucket. Run the following CLI command, replacing amzn-s3-
demo-source-bucket-resized with the name of your own destination bucket.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1548

AWS Lambda
Developer Guide
aws s3api list-objects-v2 --bucket amzn-s3-demo-source-bucket-resized
You should see output similar to the following. The Key parameter shows the ﬁlename of 
your resized image ﬁle.
{ 
    "Contents": [ 
        { 
            "Key": "resized-HappyFace.jpg", 
            "LastModified": "2023-06-06T21:40:07+00:00", 
            "ETag": "\"d8ca652ffe83ba6b721ffc20d9d7174a\"", 
            "Size": 2633, 
            "StorageClass": "STANDARD" 
        } 
    ]
}
Test your function using the Amazon S3 trigger
Now that you’ve conﬁrmed your Lambda function is operating correctly, you’re ready to test your 
complete setup by adding an image ﬁle to your Amazon S3 source bucket. When you add your 
image to the source bucket, your Lambda function should be automatically invoked. Your function 
creates a resized version of the ﬁle and stores it in your target bucket.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1549

AWS Lambda
Developer Guide
AWS Management Console
To test your Lambda function using the Amazon S3 trigger (console)
1.
To upload an image to your Amazon S3 bucket, do the following:
a.
Open the Buckets page of the Amazon S3 console and choose your source bucket.
b.
Choose Upload.
c.
Choose Add ﬁles and use the ﬁle selector to choose the image ﬁle you want to upload. 
Your image object can be any .jpg or .png ﬁle.
d.
Choose Open, then choose Upload.
2.
Verify that Lambda has saved a resized version of your image ﬁle in your target bucket by 
doing the following:
a.
Navigate back to the Buckets page of the Amazon S3 console and choose your 
destination bucket.
b.
In the Objects pane, you should now see two resized image ﬁles, one from each test 
of your Lambda function. To download your resized image, select the ﬁle, then choose
Download.
AWS CLI
To test your Lambda function using the Amazon S3 trigger (AWS CLI)
1.
From the directory containing the image you want to upload, run the following CLI 
command. Replace the --bucket parameter with the name of your source bucket. For the
--key and --body parameters, use the ﬁlename of your test image. Your test image can 
be any .jpg or .png ﬁle.
aws s3api put-object --bucket amzn-s3-demo-source-bucket --key SmileyFace.jpg --
body ./SmileyFace.jpg
2.
Verify that your function has created a thumbnail version of your image and saved it to 
your target Amazon S3 bucket. Run the following CLI command, replacing amzn-s3-
demo-source-bucket-resized with the name of your own destination bucket.
aws s3api list-objects-v2 --bucket amzn-s3-demo-source-bucket-resized
Tutorial: Use an Amazon S3 trigger to create thumbnails
1550

AWS Lambda
Developer Guide
If your function runs successfully, you’ll see output similar to the following. Your target 
bucket should now contain two resized ﬁles.
{ 
    "Contents": [ 
        { 
            "Key": "resized-HappyFace.jpg", 
            "LastModified": "2023-06-07T00:15:50+00:00", 
            "ETag": "\"7781a43e765a8301713f533d70968a1e\"", 
            "Size": 2763, 
            "StorageClass": "STANDARD" 
        }, 
        { 
            "Key": "resized-SmileyFace.jpg", 
            "LastModified": "2023-06-07T00:13:18+00:00", 
            "ETag": "\"ca536e5a1b9e32b22cd549e18792cdbc\"", 
            "Size": 1245, 
            "StorageClass": "STANDARD" 
        } 
    ]
}
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the policy that you created
1.
Open the Policies page of the IAM console.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1551

AWS Lambda
Developer Guide
2.
Select the policy that you created (AWSLambdaS3Policy).
3.
Choose Policy actions, Delete.
4.
Choose Delete.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the S3 bucket
1.
Open the Amazon S3 console.
2.
Select the bucket you created.
3.
Choose Delete.
4.
Enter the name of the bucket in the text input ﬁeld.
5.
Choose Delete bucket.
Tutorial: Use an Amazon S3 trigger to create thumbnails
1552

AWS Lambda
Developer Guide
Use Secrets Manager secrets in Lambda functions
AWS Secrets Manager helps you manage credentials, API keys, and other secrets that your Lambda 
functions need. We recommend that you use the AWS Parameters and Secrets Lambda extension
to retrieve secrets in your Lambda functions. The extension oﬀers better performance and lower 
costs compared to retrieving secrets directly using the AWS SDK.
The AWS Parameters and Secrets Lambda extension maintains a local cache of secrets, eliminating 
the need for your function to call Secrets Manager for every invocation. When your function 
requests a secret, the extension ﬁrst checks its cache. If the secret is available and hasn't expired, 
it's returned immediately. Otherwise, the extension retrieves it from Secrets Manager, caches it, 
and then returns it to your function. This caching mechanism results in faster response times and 
reduced costs by minimizing API calls to Secrets Manager.
The extension uses a simple HTTP interface compatible with any Lambda runtime. By default, it 
caches secrets for 300 seconds (5 minutes) and can hold up to 1,000 secrets. You can customize 
these settings with environment variables.
When to use Secrets Manager with Lambda
Common scenarios for using Secrets Manager with Lambda include:
• Storing database credentials that your function uses to connect to Amazon RDS or other 
databases
• Managing API keys for external services your function calls
• Storing encryption keys or other sensitive conﬁguration data
• Rotating credentials automatically without needing to update your function code
Use Secrets Manager in a Lambda function
This section assumes that you already have a Secrets Manager secret. To create a secret, see Create 
an AWS Secrets Manager secret.
Create the deployment package
Choose your preferred runtime and follow the steps to create a function that retrieves secrets from 
Secrets Manager. The example function retrieves a secret from Secrets Manager and can be used to 
access database credentials, API keys, or other sensitive conﬁguration data in your applications.
Secrets Manager
1553

AWS Lambda
Developer Guide
Python
To create a Python function
1.
Create and navigate to a new project directory. Example:
mkdir my_function
cd my_function
2.
Create a ﬁle named lambda_function.py with the following code. For secret_name, 
use the name or Amazon Resource Name (ARN) of your secret.
import json
import os
import requests
def lambda_handler(event, context): 
    try: 
        # Replace with the name or ARN of your secret 
        secret_name = "arn:aws:secretsmanager:us-
east-1:111122223333:secret:SECRET_NAME" 
         
        secrets_extension_endpoint = f"http://localhost:2773/secretsmanager/get?
secretId={secret_name}" 
        headers = {"X-Aws-Parameters-Secrets-Token": 
 os.environ.get('AWS_SESSION_TOKEN')} 
         
        response = requests.get(secrets_extension_endpoint, headers=headers) 
        print(f"Response status code: {response.status_code}") 
         
        secret = json.loads(response.text)["SecretString"] 
        print(f"Retrieved secret: {secret}") 
         
        return { 
            'statusCode': response.status_code, 
            'body': json.dumps({ 
                'message': 'Successfully retrieved secret', 
                'secretRetrieved': True 
            }) 
        } 
     
    except Exception as e: 
        print(f"Error: {str(e)}") 
Use Secrets Manager in a function
1554

AWS Lambda
Developer Guide
        return { 
            'statusCode': 500, 
            'body': json.dumps({ 
                'message': 'Error retrieving secret', 
                'error': str(e) 
            }) 
        }
3.
Create a ﬁle named requirements.txt with this content:
requests
4.
Install the dependencies:
pip install -r requirements.txt -t .
5.
Create a .zip ﬁle containing all ﬁles:
zip -r function.zip .
Node.js
To create a Node.js function
1.
Create and navigate to a new project directory. Example:
mkdir my_function
cd my_function
2.
Create a ﬁle named index.mjs with the following code. For secret_name, use the name 
or Amazon Resource Name (ARN) of your secret.
import http from 'http';
export const handler = async (event) => { 
    try { 
        // Replace with the name or ARN of your secret 
        const secretName = "arn:aws:secretsmanager:us-
east-1:111122223333:secret:SECRET_NAME"; 
        const options = { 
            hostname: 'localhost', 
Use Secrets Manager in a function
1555

AWS Lambda
Developer Guide
            port: 2773, 
            path: `/secretsmanager/get?secretId=${secretName}`, 
            headers: { 
                'X-Aws-Parameters-Secrets-Token': process.env.AWS_SESSION_TOKEN 
            } 
        }; 
        const response = await new Promise((resolve, reject) => { 
            http.get(options, (res) => { 
                let data = ''; 
                res.on('data', (chunk) => { data += chunk; }); 
                res.on('end', () => { 
                    resolve({  
                        statusCode: res.statusCode,  
                        body: data  
                    }); 
                }); 
            }).on('error', reject); 
        }); 
        const secret = JSON.parse(response.body).SecretString; 
        console.log('Retrieved secret:', secret); 
        return { 
            statusCode: response.statusCode, 
            body: JSON.stringify({ 
                message: 'Successfully retrieved secret', 
                secretRetrieved: true 
            }) 
        }; 
    } catch (error) { 
        console.error('Error:', error); 
        return { 
            statusCode: 500, 
            body: JSON.stringify({ 
                message: 'Error retrieving secret', 
                error: error.message 
            }) 
        }; 
    }
};
3.
Create a .zip ﬁle containing the index.mjs ﬁle:
Use Secrets Manager in a function
1556

AWS Lambda
Developer Guide
zip -r function.zip index.mjs
Java
To create a Java function
1.
Create a Maven project:
mvn archetype:generate \ 
    -DgroupId=example \ 
    -DartifactId=lambda-secrets-demo \ 
    -DarchetypeArtifactId=maven-archetype-quickstart \ 
    -DarchetypeVersion=1.4 \ 
    -DinteractiveMode=false
2.
Navigate to the project directory:
cd lambda-secrets-demo
3.
Open the pom.xml and replace the contents with the following:
<project xmlns="http://maven.apache.org/POM/4.0.0" 
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" 
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://
maven.apache.org/xsd/maven-4.0.0.xsd"> 
    <modelVersion>4.0.0</modelVersion> 
    <groupId>example</groupId> 
    <artifactId>lambda-secrets-demo</artifactId> 
    <version>1.0-SNAPSHOT</version> 
    <properties> 
        <maven.compiler.source>11</maven.compiler.source> 
        <maven.compiler.target>11</maven.compiler.target> 
    </properties> 
    <dependencies> 
        <dependency> 
            <groupId>com.amazonaws</groupId> 
            <artifactId>aws-lambda-java-core</artifactId> 
            <version>1.2.1</version> 
Use Secrets Manager in a function
1557

AWS Lambda
Developer Guide
        </dependency> 
    </dependencies> 
    <build> 
        <plugins> 
            <plugin> 
                <groupId>org.apache.maven.plugins</groupId> 
                <artifactId>maven-shade-plugin</artifactId> 
                <version>3.2.4</version> 
                <executions> 
                    <execution> 
                        <phase>package</phase> 
                        <goals> 
                            <goal>shade</goal> 
                        </goals> 
                        <configuration> 
                            <createDependencyReducedPom>false</
createDependencyReducedPom> 
                            <finalName>function</finalName> 
                        </configuration> 
                    </execution> 
                </executions> 
            </plugin> 
        </plugins> 
    </build>
</project>
4.
Rename the /lambda-secrets-demo/src/main/java/example/
App.java to Hello.java to match Lambda's default Java handler name 
(example.Hello::handleRequest):
mv src/main/java/example/App.java src/main/java/example/Hello.java
5.
Open the Hello.java ﬁle and replace its contents with the following. For secretName, 
use the name or Amazon Resource Name (ARN) of your secret.
package example;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
Use Secrets Manager in a function
1558

AWS Lambda
Developer Guide
import java.net.http.HttpResponse;
public class Hello implements RequestHandler<Object, String> { 
    private final HttpClient client = HttpClient.newHttpClient(); 
    @Override 
    public String handleRequest(Object input, Context context) { 
        try { 
            // Replace with the name or ARN of your secret 
            String secretName = "arn:aws:secretsmanager:us-
east-1:111122223333:secret:SECRET_NAME"; 
            String endpoint = "http://localhost:2773/secretsmanager/get?
secretId=" + secretName; 
            HttpRequest request = HttpRequest.newBuilder() 
                .uri(URI.create(endpoint)) 
                .header("X-Aws-Parameters-Secrets-Token", 
 System.getenv("AWS_SESSION_TOKEN")) 
                .GET() 
                .build(); 
            HttpResponse<String> response = client.send(request,  
                HttpResponse.BodyHandlers.ofString()); 
            String secret = response.body(); 
            secret = secret.substring(secret.indexOf("SecretString") + 15); 
            secret = secret.substring(0, secret.indexOf("\"")); 
            System.out.println("Retrieved secret: " + secret); 
            return String.format( 
                "{\"statusCode\": %d, \"body\": \"%s\"}", 
                response.statusCode(), "Successfully retrieved secret" 
            ); 
        } catch (Exception e) { 
            e.printStackTrace(); 
            return String.format( 
                "{\"body\": \"Error retrieving secret: %s\"}",  
                e.getMessage() 
            ); 
        } 
    }
}
Use Secrets Manager in a function
1559

AWS Lambda
Developer Guide
6.
Remove the test directory. Maven creates this by default, but we don't need it for this 
example.
rm -rf src/test
7.
Build the project:
mvn package
8.
Download the JAR ﬁle (target/function.jar) for later use.
Create the function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Select Author from scratch.
4.
For Function name, enter secret-retrieval-demo.
5.
Choose your preferred Runtime.
6.
Choose Create function.
To upload the deployment package
1.
In the function's Code tab, choose Upload from and select .zip ﬁle (for Python and Node.js) or
.jar ﬁle (for Java).
2.
Upload the deployment package you created earlier.
3.
Choose Save.
Add the extension
To add the AWS Parameters and Secrets Lambda extension as a layer
1.
In the function's Code tab, scroll down to Layers.
2.
Choose Add a layer.
3.
Select AWS layers.
4.
Choose AWS-Parameters-and-Secrets-Lambda-Extension.
5.
Select the latest version.
Use Secrets Manager in a function
1560

AWS Lambda
Developer Guide
6.
Choose Add.
Add permissions
To add Secrets Manager permissions to your execution role
1.
Choose the Conﬁguration tab, and then choose Permissions.
2.
Under Role name, choose the link to your execution role. This link opens the role in the IAM 
console.
3.
Choose Add permissions, and then choose Create inline policy.
4.
Choose the JSON tab and add the following policy. For Resource, enter the ARN of your 
secret.
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Allow", 
            "Action": "secretsmanager:GetSecretValue", 
            "Resource": "arn:aws:secretsmanager:us-
east-1:111122223333:secret:SECRET_NAME" 
        } 
    ]
}
5.
Choose Next.
6.
Enter a name for the policy.
Use Secrets Manager in a function
1561

AWS Lambda
Developer Guide
7.
Choose Create policy.
Test the function
To test the function
1.
Return to the Lambda console.
2.
Select the Test tab.
3.
Choose Test. You should see the following response:
Environment variables
The AWS Parameters and Secrets Lambda extension uses the following default settings. You can 
override these settings by creating the corresponding environment variables. To view the current 
settings for a function, set PARAMETERS_SECRETS_EXTENSION_LOG_LEVEL to DEBUG. The 
extension will log its conﬁguration information to CloudWatch Logs at the start of each function 
invocation.
Setting
Default 
value
Valid 
values
Environment variable
Details
HTTP port
2773
1 - 65535
PARAMETERS_SECRETS 
_EXTENSION_HTTP_PO 
RT
Port for the local HTTP 
server
Cache 
enabled
TRUE
TRUE | 
FALSE
PARAMETERS_SECRETS 
_EXTENSION_CACHE_E 
NABLED
Enable or disable the 
cache
Environment variables
1562

AWS Lambda
Developer Guide
Setting
Default 
value
Valid 
values
Environment variable
Details
Cache size
1000
0 - 1000
PARAMETERS_SECRETS 
_EXTENSION_CACHE_S 
IZE
Set to 0 to disable 
caching
Secrets 
Manager 
TTL
300 
seconds
0 - 300 
seconds
SECRETS_MANAGER_TTL
Time-to-live for cached 
secrets. Set to 0 to 
disable caching. This 
variable is ignored if the 
value for PARAMETER 
S_SECRETS_EXTENSIO 
N_CACHE_SIZE is 0.
Parameter 
Store TTL
300 
seconds
0 - 300 
seconds
SSM_PARAMETER_STOR 
E_TTL
Time-to-live for cached 
parameters. Set to 0 to 
disable caching. This 
variable is ignored if the 
value for PARAMETER 
S_SECRETS_EXTENSIO 
N_CACHE_SIZE is 0.
Log level
INFO
DEBUG 
| INFO | 
WARN | 
ERROR | 
NONE
PARAMETERS_SECRETS 
_EXTENSION_LOG_LEV 
EL
The level of detail 
reported in logs for the 
extension
Max 
connectio 
ns
3
1 or 
greater
PARAMETERS_SECRETS 
_EXTENSION_MAX_CON 
NECTIONS
Maximum number of 
HTTP connections for 
requests to Parameter 
Store or Secrets Manager
Secrets 
Manager 
timeout
0 (no 
timeout)
All whole 
numbers
SECRETS_MANAGER_TI 
MEOUT_MILLIS
Timeout for requests 
to Secrets Manager (in 
milliseconds)
Environment variables
1563

AWS Lambda
Developer Guide
Setting
Default 
value
Valid 
values
Environment variable
Details
Parameter 
Store 
timeout
0 (no 
timeout)
All whole 
numbers
SSM_PARAMETER_STOR 
E_TIMEOUT_MILLIS
Timeout for requests 
to Parameter Store (in 
milliseconds)
Working with secret rotation
If you rotate secrets frequently, the default 300-second cache duration might cause your function 
to use outdated secrets. You have two options to ensure your function uses the latest secret value:
• Reduce the cache TTL by setting the SECRETS_MANAGER_TTL environment variable to a lower 
value (in seconds). For example, setting it to 60 ensures your function will never use a secret 
that's more than one minute old.
• Use the AWSCURRENT or AWSPREVIOUS staging labels in your secret request to ensure you get 
the speciﬁc version you want:
secretsmanager/get?secretId=YOUR_SECRET_NAME&versionStage=AWSCURRENT
Choose the approach that best balances your needs for performance and freshness. A lower TTL 
means more frequent calls to Secrets Manager but ensures you're working with the most recent 
secret values.
Secret rotation
1564

AWS Lambda
Developer Guide
Using Lambda with Amazon SQS
Note
If you want to send data to a target other than a Lambda function or enrich the data before 
sending it, see  Amazon EventBridge Pipes.
You can use a Lambda function to process messages in an Amazon Simple Queue Service (Amazon 
SQS) queue. Lambda supports both  standard queues and  ﬁrst-in, ﬁrst-out (FIFO) queues for event 
source mappings. The Lambda function and the Amazon SQS queue must be in the same AWS 
Region, although they can be in diﬀerent AWS accounts.
Topics
• Understanding polling and batching behavior for Amazon SQS event source mappings
• Example standard queue message event
• Example FIFO queue message event
• Creating and conﬁguring an Amazon SQS event source mapping
• Conﬁguring scaling behavior for SQS event source mappings
• Handling errors for an SQS event source in Lambda
• Lambda parameters for Amazon SQS event source mappings
• Using event ﬁltering with an Amazon SQS event source
• Tutorial: Using Lambda with Amazon SQS
• Tutorial: Using a cross-account Amazon SQS queue as an event source
Understanding polling and batching behavior for Amazon SQS event 
source mappings
With Amazon SQS event source mappings, Lambda polls the queue and invokes your function 
synchronously with an event. Each event can contain a batch of multiple messages from the queue. 
Lambda receives these events one batch at a time, and invokes your function once for each batch. 
When your function successfully processes a batch, Lambda deletes its messages from the queue.
When Lambda receives a batch, the messages stay in the queue but are hidden for the length of 
the queue's  visibility timeout. If your function successfully processes all messages in the batch, 
SQS
1565

AWS Lambda
Developer Guide
Lambda deletes the messages from the queue. By default, if your function encounters an error 
while processing a batch, all messages in that batch become visible in the queue again after the 
visibility timeout expires. For this reason, your function code must be able to process the same 
message multiple times without unintended side eﬀects.
Warning
Lambda event source mappings process each event at least once, and duplicate processing 
of records can occur. To avoid potential issues related to duplicate events, we strongly 
recommend that you make your function code idempotent. To learn more, see How do I 
make my Lambda function idempotent in the AWS Knowledge Center.
To prevent Lambda from processing a message multiple times, you can either conﬁgure your 
event source mapping to include batch item failures in your function response, or you can use the
DeleteMessage API to remove messages from the queue as your Lambda function successfully 
processes them.
For more information about conﬁguration parameters that Lambda supports for SQS event source 
mappings, see the section called “Creating an SQS event source mapping”.
Example standard queue message event
Example Amazon SQS message event (standard queue)
{ 
    "Records": [ 
        { 
            "messageId": "059f36b4-87a3-44ab-83d2-661975830a7d", 
            "receiptHandle": "AQEBwJnKyrHigUMZj6rYigCgxlaS3SLy0a...", 
            "body": "Test message.", 
            "attributes": { 
                "ApproximateReceiveCount": "1", 
                "SentTimestamp": "1545082649183", 
                "SenderId": "AIDAIENQZJOLO23YVJ4VO", 
                "ApproximateFirstReceiveTimestamp": "1545082649185" 
            }, 
            "messageAttributes": { 
                "myAttribute": { 
                    "stringValue": "myValue",  
Example standard queue message event
1566

AWS Lambda
Developer Guide
                    "stringListValues": [],  
                    "binaryListValues": [],  
                    "dataType": "String" 
                } 
            }, 
            "md5OfBody": "e4e68fb7bd0e697a0ae8f1bb342846b3", 
            "eventSource": "aws:sqs", 
            "eventSourceARN": "arn:aws:sqs:us-east-2:123456789012:my-queue", 
            "awsRegion": "us-east-2" 
        }, 
        { 
            "messageId": "2e1424d4-f796-459a-8184-9c92662be6da", 
            "receiptHandle": "AQEBzWwaftRI0KuVm4tP+/7q1rGgNqicHq...", 
            "body": "Test message.", 
            "attributes": { 
                "ApproximateReceiveCount": "1", 
                "SentTimestamp": "1545082650636", 
                "SenderId": "AIDAIENQZJOLO23YVJ4VO", 
                "ApproximateFirstReceiveTimestamp": "1545082650649" 
            }, 
            "messageAttributes": {}, 
            "md5OfBody": "e4e68fb7bd0e697a0ae8f1bb342846b3", 
            "eventSource": "aws:sqs", 
            "eventSourceARN": "arn:aws:sqs:us-east-2:123456789012:my-queue", 
            "awsRegion": "us-east-2" 
        } 
    ]
}
By default, Lambda polls up to 10 messages in your queue at once and sends that batch to your 
function. To avoid invoking the function with a small number of records, you can conﬁgure the 
event source to buﬀer records for up to 5 minutes by conﬁguring a batch window. Before invoking 
the function, Lambda continues to poll messages from the standard queue until the batch window 
expires, the invocation payload size quota is reached, or the conﬁgured maximum batch size is 
reached.
If you're using a batch window and your SQS queue contains very low traﬃc, Lambda might wait 
for up to 20 seconds before invoking your function. This is true even if you set a batch window 
lower than 20 seconds.
Example standard queue message event
1567

AWS Lambda
Developer Guide
Note
In Java, you might experience null pointer errors when deserializing JSON. This could 
be due to how case of "Records" and "eventSourceARN" is converted by the JSON object 
mapper.
Example FIFO queue message event
For FIFO queues, records contain additional attributes that are related to deduplication and 
sequencing.
Example Amazon SQS message event (FIFO queue)
{ 
    "Records": [ 
        { 
            "messageId": "11d6ee51-4cc7-4302-9e22-7cd8afdaadf5", 
            "receiptHandle": "AQEBBX8nesZEXmkhsmZeyIE8iQAMig7qw...", 
            "body": "Test message.", 
            "attributes": { 
                "ApproximateReceiveCount": "1", 
                "SentTimestamp": "1573251510774", 
                 "SequenceNumber": "18849496460467696128", 
                "MessageGroupId": "1",
                "SenderId": "AIDAIO23YVJENQZJOL4VO", 
                 "MessageDeduplicationId": "1",
                "ApproximateFirstReceiveTimestamp": "1573251510774" 
            }, 
            "messageAttributes": {}, 
            "md5OfBody": "e4e68fb7bd0e697a0ae8f1bb342846b3", 
            "eventSource": "aws:sqs", 
            "eventSourceARN": "arn:aws:sqs:us-east-2:123456789012:fifo.fifo", 
            "awsRegion": "us-east-2" 
        } 
    ]
}
Example FIFO queue message event
1568

AWS Lambda
Developer Guide
Creating and conﬁguring an Amazon SQS event source mapping
To process Amazon SQS messages with Lambda, conﬁgure your queue with the appropriate 
settings, then create a Lambda event source mapping.
Conﬁguring a queue to use with Lambda
If you don't already have an existing Amazon SQS queue, create one to serve as an event source for 
your Lambda function. The Lambda function and the Amazon SQS queue must be in the same AWS 
Region, although they can be in diﬀerent AWS accounts.
To allow your function time to process each batch of records, set the source queue's  visibility 
timeout to at least six times the conﬁguration timeout on your function. The extra time allows 
Lambda to retry if your function is throttled while processing a previous batch.
By default, if Lambda encounters an error at any point while processing a batch, all messages 
in that batch return to the queue. After the  visibility timeout, the messages become visible to 
Lambda again. You can conﬁgure your event source mapping to use  partial batch responses to 
return only the failed messages back to the queue. In addition, if your function fails to process a 
message multiple times, Amazon SQS can send it to a  dead-letter queue. We recommend setting 
the maxReceiveCount on your source queue's  redrive policy to at least 5. This gives Lambda a 
few chances to retry before sending failed messages directly to the dead-letter queue.
Setting up Lambda execution role permissions
The  AWSLambdaSQSQueueExecutionRole AWS managed policy includes the permissions that 
Lambda needs to read from your Amazon SQS queue. You can add this managed policy to your 
function's execution role.
Optionally, if you're using an encrypted queue, you also need to add the following permission to 
your execution role:
• kms:Decrypt
Creating an SQS event source mapping
Create an event source mapping to tell Lambda to send items from your queue to a Lambda 
function. You can create multiple event source mappings to process items from multiple queues 
Create mapping
1569

AWS Lambda
Developer Guide
with a single function. When Lambda invokes the target function, the event can contain multiple 
items, up to a conﬁgurable maximum batch size.
To conﬁgure your function to read from Amazon SQS, attach the 
AWSLambdaSQSQueueExecutionRole AWS managed policy to your execution role. Then, create an
SQS event source mapping from the console using the following steps.
To add permissions and create a trigger
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Choose the Conﬁguration tab, and then choose Permissions.
4.
Under Role name, choose the link to your execution role. This link opens the role in the IAM 
console.
5.
Choose Add permissions, and then choose Attach policies.
6.
In the search ﬁeld, enter AWSLambdaSQSQueueExecutionRole. Add this policy to your 
execution role. This is an AWS managed policy that contains the permissions your function 
needs to read from an Amazon SQS queue. For more information about this policy, see 
AWSLambdaSQSQueueExecutionRole in the AWS Managed Policy Reference.
7.
Go back to your function in the Lambda console. Under Function overview, choose Add 
trigger.
Create mapping
1570

AWS Lambda
Developer Guide
8.
Choose a trigger type.
9.
Conﬁgure the required options, and then choose Add.
Lambda supports the following conﬁguration options for Amazon SQS event sources:
SQS queue
The Amazon SQS queue to read records from. The Lambda function and the Amazon SQS queue 
must be in the same AWS Region, although they can be in diﬀerent AWS accounts.
Enable trigger
The status of the event source mapping. Enable trigger is selected by default.
Batch size
The maximum number of records to send to the function in each batch. For a standard queue, 
this can be up to 10,000 records. For a FIFO queue, the maximum is 10. For a batch size over 
10, you must also set the batch window (MaximumBatchingWindowInSeconds) to at least 1 
second.
Conﬁgure your  function timeout to allow enough time to process an entire batch of items. If 
items take a long time to process, choose a smaller batch size. A large batch size can improve 
eﬃciency for workloads that are very fast or have a lot of overhead. If you conﬁgure reserved 
concurrency on your function, set a minimum of ﬁve concurrent executions to reduce the 
chance of throttling errors when Lambda invokes your function.
Lambda passes all of the records in the batch to the function in a single call, as long as the total 
size of the events doesn't exceed the  invocation payload size quota for synchronous invocation 
(6 MB). Both Lambda and Amazon SQS generate metadata for each record. This additional 
metadata is counted towards the total payload size and can cause the total number of records 
sent in a batch to be lower than your conﬁgured batch size. The metadata ﬁelds that Amazon 
SQS sends can be variable in length. For more information about the Amazon SQS metadata 
ﬁelds, see the ReceiveMessage API operation documentation in the Amazon Simple Queue 
Service API Reference.
Batch window
The maximum amount of time to gather records before invoking the function, in seconds. This 
applies only to standard queues.
Create mapping
1571

AWS Lambda
Developer Guide
If you're using a batch window greater than 0 seconds, you must account for the 
increased processing time in your queue's  visibility timeout. We recommend setting 
your queue's visibility timeout to six times your function timeout, plus the value of
MaximumBatchingWindowInSeconds. This allows time for your Lambda function to process 
each batch of events and to retry in the event of a throttling error.
When messages become available, Lambda starts processing messages in batches. Lambda 
starts processing ﬁve batches at a time with ﬁve concurrent invocations of your function. If 
messages are still available, Lambda adds up to 300 more instances of your function a minute, 
up to a maximum of 1,000 function instances. To learn more about function scaling and 
concurrency, see Lambda function scaling.
To process more messages, you can optimize your Lambda function for higher throughput. For 
more information, see  Understanding how AWS Lambda scales with Amazon SQS standard 
queues.
Maximum concurrency
The maximum number of concurrent functions that the event source can invoke. For more 
information, see Conﬁguring maximum concurrency for Amazon SQS event sources.
Filter criteria
Add ﬁlter criteria to control which events Lambda sends to your function for processing. For 
more information, see Control which events Lambda sends to your function.
Conﬁguring scaling behavior for SQS event source mappings
For standard queues, Lambda uses  long polling to poll a queue until it becomes active. When 
messages are available, Lambda starts processing ﬁve batches at a time with ﬁve concurrent 
invocations of your function. If messages are still available, Lambda increases the number of 
processes that are reading batches by up to 300 more instances per minute. The maximum number 
of batches that an event source mapping can process simultaneously is 1,000. When traﬃc is low, 
Lambda scales back the processing to ﬁve concurrent batches, and can optimize to as few as 2 
concurrent batches to reduce the SQS calls and corresponding costs. However, this optimization is 
not available when you enable the maximum concurrency setting.
For FIFO queues, Lambda sends messages to your function in the order that it receives them. When 
you send a message to a FIFO queue, you specify a message group ID. Amazon SQS ensures that 
Scaling behavior
1572

AWS Lambda
Developer Guide
messages in the same group are delivered to Lambda in order. When Lambda reads your messages 
into batches, each batch may contain messages from more than one message group, but the order 
of the messages is maintained. If your function returns an error, the function attempts all retries on 
the aﬀected messages before Lambda receives additional messages from the same group.
Conﬁguring maximum concurrency for Amazon SQS event sources
You can use the maximum concurrency setting to control scaling behavior for your SQS event 
sources. The maximum concurrency setting limits the number of concurrent instances of the 
function that an Amazon SQS event source can invoke. Maximum concurrency is an event source-
level setting. If you have multiple Amazon SQS event sources mapped to one function, each event 
source can have a separate maximum concurrency setting. You can use maximum concurrency to 
prevent one queue from using all of the function's reserved concurrency or the rest of the account's 
concurrency quota. There is no charge for conﬁguring maximum concurrency on an Amazon SQS 
event source.
Importantly, maximum concurrency and reserved concurrency are two independent settings. 
Don't set maximum concurrency higher than the function's reserved concurrency. If you conﬁgure 
maximum concurrency, make sure that your function's reserved concurrency is greater than or 
equal to the total maximum concurrency for all Amazon SQS event sources on the function. 
Otherwise, Lambda may throttle your messages.
When your account's concurrency quota is set to the default value of 1,000, an Amazon SQS 
event source mapping can scale to invoke function instances up to this value, unless you specify a 
maximum concurrency.
If you receive an increase to your account's default concurrency quota, Lambda may not be able 
to invoke concurrent functions instances up to your new quota. By default, Lambda can scale to 
invoke up to 1,250 concurrent function instances for an Amazon SQS event source mapping. If 
this is insuﬃcient for your use case, contact AWS support to discuss an increase to your account's 
Amazon SQS event source mapping concurrency.
Note
For FIFO queues, concurrent invocations are capped either by the number of message 
group IDs (messageGroupId) or the maximum concurrency setting—whichever is lower. 
For example, if you have six message group IDs and maximum concurrency is set to 10, your 
function can have a maximum of six concurrent invocations.
Scaling behavior
1573

AWS Lambda
Developer Guide
You can conﬁgure maximum concurrency on new and existing Amazon SQS event source mappings.
Conﬁgure maximum concurrency using the Lambda console
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Under Function overview, choose SQS. This opens the Conﬁguration tab.
4.
Select the Amazon SQS trigger and choose Edit.
5.
For Maximum concurrency, enter a number between 2 and 1,000. To turn oﬀ maximum 
concurrency, leave the box empty.
6.
Choose Save.
Conﬁgure maximum concurrency using the AWS Command Line Interface (AWS CLI)
Use the update-event-source-mapping command with the --scaling-config option. Example:
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --scaling-config '{"MaximumConcurrency":5}'
To turn oﬀ maximum concurrency, enter an empty value for --scaling-config:
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --scaling-config "{}"
Conﬁgure maximum concurrency using the Lambda API
Use the CreateEventSourceMapping or UpdateEventSourceMapping action with a ScalingConﬁg
object.
Handling errors for an SQS event source in Lambda
To handle errors related to an SQS event source, Lambda automatically uses a retry strategy with 
a backoﬀ strategy. You can also customize error handling behavior by conﬁguring your SQS event 
source mapping to return partial batch responses.
Error handling
1574

AWS Lambda
Developer Guide
Backoﬀ strategy for failed invocations
When an invocation fails, Lambda attempts to retry the invocation while implementing a backoﬀ 
strategy. The backoﬀ strategy diﬀers slightly depending on whether Lambda encountered the 
failure due to an error in your function code, or due to throttling.
• If your function code caused the error, Lambda will stop processing and retrying the invocation. 
In the meantime, Lambda gradually backs oﬀ, reducing the amount of concurrency allocated 
to your Amazon SQS event source mapping. After your queue's visibility timeout runs out, the 
message will again reappear in the queue.
• If the invocation fails due to throttling, Lambda gradually backs oﬀ retries by reducing the 
amount of concurrency allocated to your Amazon SQS event source mapping. Lambda continues 
to retry the message until the message's timestamp exceeds your queue's visibility timeout, at 
which point Lambda drops the message.
Implementing partial batch responses
When your Lambda function encounters an error while processing a batch, all messages in that 
batch become visible in the queue again by default, including messages that Lambda processed 
successfully. As a result, your function can end up processing the same message several times.
To avoid reprocessing successfully processed messages in a failed batch, you can conﬁgure your 
event source mapping to make only the failed messages visible again. This is called a partial 
batch response. To turn on partial batch responses, specify ReportBatchItemFailures for 
the FunctionResponseTypes action when conﬁguring your event source mapping. This lets your 
function return a partial success, which can help reduce the number of unnecessary retries on 
records.
When ReportBatchItemFailures is activated, Lambda doesn't scale down message polling
when function invocations fail. If you expect some messages to fail—and you don't want those 
failures to impact the message processing rate—use ReportBatchItemFailures.
Note
Keep the following in mind when using partial batch responses:
• If your function throws an exception, the entire batch is considered a complete failure.
Error handling
1575

AWS Lambda
Developer Guide
• If you're using this feature with a FIFO queue, your function should stop processing 
messages after the ﬁrst failure and return all failed and unprocessed messages in
batchItemFailures. This helps preserve the ordering of messages in your queue.
To activate partial batch reporting
1.
Review the Best practices for implementing partial batch responses.
2.
Run the following command to activate ReportBatchItemFailures for your function. 
To retrieve your event source mapping's UUID, run the list-event-source-mappings AWS CLI 
command.
aws lambda update-event-source-mapping \
--uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \
--function-response-types "ReportBatchItemFailures"
3.
Update your function code to catch all exceptions and return failed messages in a
batchItemFailures JSON response. The batchItemFailures response must include a list 
of message IDs, as itemIdentifier JSON values.
For example, suppose you have a batch of ﬁve messages, with message IDs id1, id2, id3,
id4, and id5. Your function successfully processes id1, id3, and id5. To make messages id2
and id4 visible again in your queue, your function should return the following response:
{  
  "batchItemFailures": [  
        { 
            "itemIdentifier": "id2" 
        }, 
        { 
            "itemIdentifier": "id4" 
        } 
    ]
}
Here are some examples of function code that return the list of failed message IDs in the 
batch:
Error handling
1576

AWS Lambda
Developer Guide
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
using Amazon.Lambda.Core;
using Amazon.Lambda.SQSEvents;
// Assembly attribute to enable the Lambda function's JSON input to be 
 converted into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJson
namespace sqsSample;
public class Function
{ 
    public async Task<SQSBatchResponse> FunctionHandler(SQSEvent evnt, 
 ILambdaContext context) 
    { 
        List<SQSBatchResponse.BatchItemFailure> batchItemFailures = new 
 List<SQSBatchResponse.BatchItemFailure>(); 
        foreach(var message in evnt.Records) 
        { 
            try 
            { 
                //process your message 
                await ProcessMessageAsync(message, context); 
            } 
            catch (System.Exception) 
            { 
                //Add failed message identifier to the batchItemFailures list 
Error handling
1577

AWS Lambda
Developer Guide
                batchItemFailures.Add(new 
 SQSBatchResponse.BatchItemFailure{ItemIdentifier=message.MessageId});  
            } 
        } 
        return new SQSBatchResponse(batchItemFailures); 
    } 
    private async Task ProcessMessageAsync(SQSEvent.SQSMessage message, 
 ILambdaContext context) 
    { 
        if (String.IsNullOrEmpty(message.Body)) 
        { 
            throw new Exception("No Body in SQS Message."); 
        } 
        context.Logger.LogInformation($"Processed message {message.Body}"); 
        // TODO: Do interesting work based on the new message 
        await Task.CompletedTask; 
    }
}
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "encoding/json" 
 "fmt" 
 "github.com/aws/aws-lambda-go/events" 
Error handling
1578

AWS Lambda
Developer Guide
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(ctx context.Context, sqsEvent events.SQSEvent) 
 (map[string]interface{}, error) { 
 batchItemFailures := []map[string]interface{}{} 
 for _, message := range sqsEvent.Records { 
   
  if /* Your message processing condition here */ {    
   batchItemFailures = append(batchItemFailures, map[string]interface{}
{"itemIdentifier": message.MessageId}) 
  } 
 } 
 sqsBatchResponse := map[string]interface{}{ 
  "batchItemFailures": batchItemFailures, 
 } 
 return sqsBatchResponse, nil
}
func main() { 
 lambda.Start(handler)
}
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import com.amazonaws.services.lambda.runtime.Context;
Error handling
1579

AWS Lambda
Developer Guide
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.SQSEvent;
import com.amazonaws.services.lambda.runtime.events.SQSBatchResponse; 
  
import java.util.ArrayList;
import java.util.List; 
  
public class ProcessSQSMessageBatch implements RequestHandler<SQSEvent, 
 SQSBatchResponse> { 
    @Override 
    public SQSBatchResponse handleRequest(SQSEvent sqsEvent, Context context) 
 { 
  
         List<SQSBatchResponse.BatchItemFailure> batchItemFailures = new 
 ArrayList<SQSBatchResponse.BatchItemFailure>(); 
         String messageId = ""; 
         for (SQSEvent.SQSMessage message : sqsEvent.getRecords()) { 
             try { 
                 //process your message 
             } catch (Exception e) { 
                 //Add failed message identifier to the batchItemFailures 
 list 
                 batchItemFailures.add(new 
 SQSBatchResponse.BatchItemFailure(message.getMessageId())); 
             } 
         } 
         return new SQSBatchResponse(batchItemFailures); 
     }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using JavaScript.
Error handling
1580

AWS Lambda
Developer Guide
// Node.js 20.x Lambda runtime, AWS SDK for Javascript V3
export const handler = async (event, context) => { 
    const batchItemFailures = []; 
    for (const record of event.Records) { 
        try { 
            await processMessageAsync(record, context); 
        } catch (error) { 
            batchItemFailures.push({ itemIdentifier: record.messageId }); 
        } 
    } 
    return { batchItemFailures };
};
async function processMessageAsync(record, context) { 
    if (record.body && record.body.includes("error")) { 
        throw new Error("There is an error in the SQS Message."); 
    } 
    console.log(`Processed message: ${record.body}`);
}
Reporting SQS batch item failures with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { SQSEvent, SQSBatchResponse, Context, SQSBatchItemFailure, 
 SQSRecord } from 'aws-lambda';
export const handler = async (event: SQSEvent, context: Context): 
 Promise<SQSBatchResponse> => { 
    const batchItemFailures: SQSBatchItemFailure[] = []; 
    for (const record of event.Records) { 
        try { 
            await processMessageAsync(record); 
        } catch (error) { 
            batchItemFailures.push({ itemIdentifier: record.messageId }); 
        } 
    } 
    return {batchItemFailures: batchItemFailures};
};
Error handling
1581

AWS Lambda
Developer Guide
async function processMessageAsync(record: SQSRecord): Promise<void> { 
    if (record.body && record.body.includes("error")) { 
        throw new Error('There is an error in the SQS Message.'); 
    } 
    console.log(`Processed message ${record.body}`);
}
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using PHP.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
<?php
use Bref\Context\Context;
use Bref\Event\Sqs\SqsEvent;
use Bref\Event\Sqs\SqsHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler extends SqsHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws JsonException 
Error handling
1582

AWS Lambda
Developer Guide
     * @throws \Bref\Event\InvalidLambdaEvent 
     */ 
    public function handleSqs(SqsEvent $event, Context $context): void 
    { 
        $this->logger->info("Processing SQS records"); 
        $records = $event->getRecords(); 
        foreach ($records as $record) { 
            try { 
                // Assuming the SQS message is in JSON format 
                $message = json_decode($record->getBody(), true); 
                $this->logger->info(json_encode($message)); 
                // TODO: Implement your custom processing logic here 
            } catch (Exception $e) { 
                $this->logger->error($e->getMessage()); 
                // failed processing the record 
                $this->markAsFailed($record); 
            } 
        } 
        $totalRecords = count($records); 
        $this->logger->info("Successfully processed $totalRecords SQS 
 records"); 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using Python.
Error handling
1583

AWS Lambda
Developer Guide
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def lambda_handler(event, context): 
    if event: 
        batch_item_failures = [] 
        sqs_batch_response = {} 
      
        for record in event["Records"]: 
            try: 
                # process message 
            except Exception as e: 
                batch_item_failures.append({"itemIdentifier": 
 record['messageId']}) 
         
        sqs_batch_response["batchItemFailures"] = batch_item_failures 
        return sqs_batch_response
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using Ruby.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
require 'json'
def lambda_handler(event:, context:) 
  if event 
    batch_item_failures = [] 
    sqs_batch_response = {} 
    event["Records"].each do |record| 
Error handling
1584

AWS Lambda
Developer Guide
      begin 
        # process message 
      rescue StandardError => e 
        batch_item_failures << {"itemIdentifier" => record['messageId']} 
      end 
    end 
    sqs_batch_response["batchItemFailures"] = batch_item_failures 
    return sqs_batch_response 
  end
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and 
run in the Serverless examples repository.
Reporting SQS batch item failures with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::{ 
    event::sqs::{SqsBatchResponse, SqsEvent}, 
    sqs::{BatchItemFailure, SqsMessage},
};
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
async fn process_record(_: &SqsMessage) -> Result<(), Error> { 
    Err(Error::from("Error processing message"))
}
async fn function_handler(event: LambdaEvent<SqsEvent>) -> 
 Result<SqsBatchResponse, Error> { 
    let mut batch_item_failures = Vec::new(); 
    for record in event.payload.records { 
Error handling
1585

AWS Lambda
Developer Guide
        match process_record(&record).await { 
            Ok(_) => (), 
            Err(_) => batch_item_failures.push(BatchItemFailure { 
                item_identifier: record.message_id.unwrap(), 
            }), 
        } 
    } 
    Ok(SqsBatchResponse { 
        batch_item_failures, 
    })
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    run(service_fn(function_handler)).await
}
If the failed events do not return to the queue, see How do I troubleshoot Lambda function SQS 
ReportBatchItemFailures? in the AWS Knowledge Center.
Success and failure conditions
Lambda treats a batch as a complete success if your function returns any of the following:
• An empty batchItemFailures list
• A null batchItemFailures list
• An empty EventResponse
• A null EventResponse
Lambda treats a batch as a complete failure if your function returns any of the following:
• An invalid JSON response
• An empty string itemIdentifier
• A null itemIdentifier
• An itemIdentifier with a bad key name
• An itemIdentifier value with a message ID that doesn't exist
Error handling
1586

AWS Lambda
Developer Guide
CloudWatch metrics
To determine whether your function is correctly reporting batch item failures, you can monitor the
NumberOfMessagesDeleted and ApproximateAgeOfOldestMessage Amazon SQS metrics in 
Amazon CloudWatch.
• NumberOfMessagesDeleted tracks the number of messages removed from your queue. If this 
drops to 0, this is a sign that your function response is not correctly returning failed messages.
• ApproximateAgeOfOldestMessage tracks how long the oldest message has stayed in your 
queue. A sharp increase in this metric can indicate that your function is not correctly returning 
failed messages.
Lambda parameters for Amazon SQS event source mappings
All Lambda event source types share the same CreateEventSourceMapping and
UpdateEventSourceMapping API operations. However, only some of the parameters apply to 
Amazon SQS.
Parameter
Required
Default
Notes
BatchSize
N
10
For standard queues, 
the maximum 
is 10,000. For 
FIFO queues, the 
maximum is 10.
Enabled
N
true
none
EventSourceArn
Y
N/A
The ARN of the data 
stream or a stream 
consumer
FunctionName
Y
N/A
none
FilterCriteria
N
N/A
Control which events 
Lambda sends to 
your function
Parameters
1587

AWS Lambda
Developer Guide
Parameter
Required
Default
Notes
FunctionResponseTy 
pes
N
N/A
To let your function 
report speciﬁc 
failures in a batch, 
include the value
ReportBat 
chItemFailures
in FunctionR 
esponseTypes
. 
For more informati 
on, see Implement 
ing partial batch 
responses.
MaximumBa 
tchingWindowInSeco 
nds
N
0
Batching window is 
not supported for 
FIFO queues
ScalingConﬁg
N
N/A
Conﬁguring 
maximum concurren 
cy for Amazon SQS 
event sources
Using event ﬁltering with an Amazon SQS event source
You can use event ﬁltering to control which records from a stream or queue Lambda sends to your 
function. For general information about how event ﬁltering works, see the section called “Event 
ﬁltering”.
This section focuses on event ﬁltering for Amazon SQS event sources.
Note
Amazon SQS event source mappings only support ﬁltering on the body key.
Event ﬁltering
1588

AWS Lambda
Developer Guide
Topics
• Amazon SQS event ﬁltering basics
Amazon SQS event ﬁltering basics
Suppose your Amazon SQS queue contains messages in the following JSON format.
{ 
    "RecordNumber": 1234, 
    "TimeStamp": "yyyy-mm-ddThh:mm:ss", 
    "RequestCode": "AAAA"
}
An example record for this queue would look as follows.
{ 
    "messageId": "059f36b4-87a3-44ab-83d2-661975830a7d", 
    "receiptHandle": "AQEBwJnKyrHigUMZj6rYigCgxlaS3SLy0a...", 
    "body": "{\n "RecordNumber": 1234,\n "TimeStamp": "yyyy-mm-ddThh:mm:ss",\n 
 "RequestCode": "AAAA"\n}", 
    "attributes": { 
        "ApproximateReceiveCount": "1", 
        "SentTimestamp": "1545082649183", 
        "SenderId": "AIDAIENQZJOLO23YVJ4VO", 
        "ApproximateFirstReceiveTimestamp": "1545082649185" 
        }, 
    "messageAttributes": {}, 
    "md5OfBody": "e4e68fb7bd0e697a0ae8f1bb342846b3", 
    "eventSource": "aws:sqs", 
    "eventSourceARN": "arn:aws:sqs:us-west-2:123456789012:my-queue", 
    "awsRegion": "us-west-2"
}
To ﬁlter based on the contents of your Amazon SQS messages, use the body key in the Amazon 
SQS message record. Suppose you want to process only those records where the RequestCode in 
your Amazon SQS message is “BBBB.” The FilterCriteria object would be as follows.
{ 
    "Filters": [ 
        { 
Event ﬁltering
1589

AWS Lambda
Developer Guide
            "Pattern": "{ \"body\" : { \"RequestCode\" : [ \"BBBB\" ] } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "body": { 
        "RequestCode": [ "BBBB" ] 
        }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
{ "body" : { "RequestCode" : [ "BBBB" ] } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:sqs:us-east-2:123456789012:my-queue \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"body\" : { \"RequestCode\" : 
 [ \"BBBB\" ] } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"body\" : { \"RequestCode\" : 
 [ \"BBBB\" ] } }"}]}'
Event ﬁltering
1590

AWS Lambda
Developer Guide
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "body" : { "RequestCode" : [ "BBBB" ] } }'
Suppose you want your function to process only those records where RecordNumber is greater 
than 9999. The FilterCriteria object would be as follows.
{ 
    "Filters": [ 
        { 
            "Pattern": "{ \"body\" : { \"RecordNumber\" : [ { \"numeric\": [ \">\", 
 9999 ] } ] } }" 
        } 
    ]
}
For added clarity, here is the value of the ﬁlter's Pattern expanded in plain JSON.
{ 
    "body": { 
        "RecordNumber": [ 
            { 
                "numeric": [ ">", 9999 ] 
            } 
        ] 
    }
}
You can add your ﬁlter using the console, AWS CLI or an AWS SAM template.
Console
To add this ﬁlter using the console, follow the instructions in Attaching ﬁlter criteria to an event 
source mapping (console) and enter the following string for the Filter criteria.
Event ﬁltering
1591

AWS Lambda
Developer Guide
{ "body" : { "RecordNumber" : [ { "numeric": [ ">", 9999 ] } ] } }
AWS CLI
To create a new event source mapping with these ﬁlter criteria using the AWS Command Line 
Interface (AWS CLI), run the following command.
aws lambda create-event-source-mapping \ 
    --function-name my-function \ 
    --event-source-arn arn:aws:sqs:us-east-2:123456789012:my-queue \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"body\" : { \"RecordNumber\" : 
 [ { \"numeric\": [ \">\", 9999 ] } ] } }"}]}'
To add these ﬁlter criteria to an existing event source mapping, run the following command.
aws lambda update-event-source-mapping \ 
    --uuid "a1b2c3d4-5678-90ab-cdef-11111EXAMPLE" \ 
    --filter-criteria '{"Filters": [{"Pattern": "{ \"body\" : { \"RecordNumber\" : 
 [ { \"numeric\": [ \">\", 9999 ] } ] } }"}]}'
AWS SAM
To add this ﬁlter using AWS SAM, add the following snippet to the YAML template for your 
event source.
FilterCriteria: 
  Filters: 
    - Pattern: '{ "body" : { "RecordNumber" : [ { "numeric": [ ">", 9999 ] } ] } }'
For Amazon SQS, the message body can be any string. However, this can be problematic if your
FilterCriteria expect body to be in a valid JSON format. The reverse scenario is also true—
if the incoming message body is in JSON format but your ﬁlter criteria expects body to be a plain 
string, this can lead to unintended behavior.
To avoid this issue, ensure that the format of body in your FilterCriteria matches the 
expected format of body in messages that you receive from your queue. Before ﬁltering your 
messages, Lambda automatically evaluates the format of the incoming message body and of your 
ﬁlter pattern for body. If there is a mismatch, Lambda drops the message. The following table 
summarizes this evaluation:
Event ﬁltering
1592

AWS Lambda
Developer Guide
Incoming message body
format
Filter pattern body format
Resulting action
Plain string
Plain string
Lambda ﬁlters based on your 
ﬁlter criteria.
Plain string
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Plain string
Valid JSON
Lambda drops the message.
Valid JSON
Plain string
Lambda drops the message.
Valid JSON
No ﬁlter pattern for data 
properties
Lambda ﬁlters (on the other 
metadata properties only) 
based on your ﬁlter criteria.
Valid JSON
Valid JSON
Lambda ﬁlters based on your 
ﬁlter criteria.
Tutorial: Using Lambda with Amazon SQS
In this tutorial, you create a Lambda function that consumes messages from an Amazon Simple 
Queue Service (Amazon SQS) queue. The Lambda function runs whenever a new message is added 
to the queue. The function writes the messages to an Amazon CloudWatch Logs stream. The 
following diagram shows the AWS resources you use to complete the tutorial.
Tutorial
1593

AWS Lambda
Developer Guide
To complete this tutorial, you carry out the following steps:
1. Create a Lambda function that writes messages to CloudWatch Logs.
2. Create an Amazon SQS queue.
3. Create a Lambda event source mapping. The event source mapping reads the Amazon SQS 
queue and invokes your Lambda function when a new message is added.
4. Test the setup by adding messages to your queue and monitoring the results in CloudWatch 
Logs.
Prerequisites
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Tutorial
1594

AWS Lambda
Developer Guide
Create the execution role
An execution role is an AWS Identity and Access Management (IAM) role that grants a Lambda 
function permission to access AWS services and resources. To allow your function to read items 
from Amazon SQS, attach the AWSLambdaSQSQueueExecutionRole permissions policy.
To create an execution role and attach an Amazon SQS permissions policy
1.
Open the Roles page of the IAM console.
2.
Choose Create role.
3.
For Trusted entity type, choose AWS service.
4.
For Use case, choose Lambda.
5.
Choose Next.
6.
In the Permissions policies search box, enter AWSLambdaSQSQueueExecutionRole.
7.
Select the AWSLambdaSQSQueueExecutionRole policy, and then choose Next.
8.
Under Role details, for Role name, enter lambda-sqs-role, then choose Create role.
After role creation, note down the Amazon Resource Name (ARN) of your execution role. You'll 
need it in later steps.
Tutorial
1595

AWS Lambda
Developer Guide
Create the function
Create a Lambda function that processes your Amazon SQS messages. The function code logs the 
body of the Amazon SQS message to CloudWatch Logs.
This tutorial uses the Node.js 18.x runtime, but we've also provided example code in other runtime 
languages. You can select the tab in the following box to see code for the runtime you're interested 
in. The JavaScript code you'll use in this step is in the ﬁrst example shown in the JavaScript tab.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0 
using Amazon.Lambda.Core;
using Amazon.Lambda.SQSEvents;
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
Tutorial
1596

AWS Lambda
Developer Guide
namespace SqsIntegrationSampleCode
{ 
    public async Task FunctionHandler(SQSEvent evnt, ILambdaContext context) 
    { 
        foreach (var message in evnt.Records) 
        { 
            await ProcessMessageAsync(message, context); 
        } 
        context.Logger.LogInformation("done"); 
    } 
    private async Task ProcessMessageAsync(SQSEvent.SQSMessage message, 
 ILambdaContext context) 
    { 
        try 
        { 
            context.Logger.LogInformation($"Processed message {message.Body}"); 
            // TODO: Do interesting work based on the new message 
            await Task.CompletedTask; 
        } 
        catch (Exception e) 
        { 
            //You can use Dead Letter Queue to handle failures. By configuring a 
 Lambda DLQ. 
            context.Logger.LogError($"An error occurred"); 
            throw; 
        } 
    }
}
Tutorial
1597

AWS Lambda
Developer Guide
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package integration_sqs_to_lambda
import ( 
 "fmt" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(event events.SQSEvent) error { 
 for _, record := range event.Records { 
  err := processMessage(record) 
  if err != nil { 
   return err 
  } 
 } 
 fmt.Println("done") 
 return nil
}
func processMessage(record events.SQSMessage) error { 
 fmt.Printf("Processed message %s\n", record.Body) 
 // TODO: Do interesting work based on the new message 
 return nil
}
func main() { 
 lambda.Start(handler)
}
Tutorial
1598

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.SQSEvent;
import com.amazonaws.services.lambda.runtime.events.SQSEvent.SQSMessage;
public class Function implements RequestHandler<SQSEvent, Void> { 
    @Override 
    public Void handleRequest(SQSEvent sqsEvent, Context context) { 
        for (SQSMessage msg : sqsEvent.getRecords()) { 
            processMessage(msg, context); 
        } 
        context.getLogger().log("done"); 
        return null; 
    } 
    private void processMessage(SQSMessage msg, Context context) { 
        try { 
            context.getLogger().log("Processed message " + msg.getBody()); 
            // TODO: Do interesting work based on the new message 
        } catch (Exception e) { 
            context.getLogger().log("An error occurred"); 
            throw e; 
        } 
Tutorial
1599

AWS Lambda
Developer Guide
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using JavaScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
exports.handler = async (event, context) => { 
  for (const message of event.Records) { 
    await processMessageAsync(message); 
  } 
  console.info("done");
};
async function processMessageAsync(message) { 
  try { 
    console.log(`Processed message ${message.body}`); 
    // TODO: Do interesting work based on the new message 
    await Promise.resolve(1); //Placeholder for actual async work 
  } catch (err) { 
    console.error("An error occurred"); 
    throw err; 
  }
}
Consuming an SQS event with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { SQSEvent, Context, SQSHandler, SQSRecord } from "aws-lambda";
Tutorial
1600

AWS Lambda
Developer Guide
export const functionHandler: SQSHandler = async ( 
  event: SQSEvent, 
  context: Context
): Promise<void> => { 
  for (const message of event.Records) { 
    await processMessageAsync(message); 
  } 
  console.info("done");
};
async function processMessageAsync(message: SQSRecord): Promise<any> { 
  try { 
    console.log(`Processed message ${message.body}`); 
    // TODO: Do interesting work based on the new message 
    await Promise.resolve(1); //Placeholder for actual async work 
  } catch (err) { 
    console.error("An error occurred"); 
    throw err; 
  }
}
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using PHP.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
<?php
# using bref/bref and bref/logger for simplicity
use Bref\Context\Context;
Tutorial
1601

AWS Lambda
Developer Guide
use Bref\Event\InvalidLambdaEvent;
use Bref\Event\Sqs\SqsEvent;
use Bref\Event\Sqs\SqsHandler;
use Bref\Logger\StderrLogger;
require __DIR__ . '/vendor/autoload.php';
class Handler extends SqsHandler
{ 
    private StderrLogger $logger; 
    public function __construct(StderrLogger $logger) 
    { 
        $this->logger = $logger; 
    } 
    /** 
     * @throws InvalidLambdaEvent 
     */ 
    public function handleSqs(SqsEvent $event, Context $context): void 
    { 
        foreach ($event->getRecords() as $record) { 
            $body = $record->getBody(); 
            // TODO: Do interesting work based on the new message 
        } 
    }
}
$logger = new StderrLogger();
return new Handler($logger);
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using Python.
Tutorial
1602

AWS Lambda
Developer Guide
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def lambda_handler(event, context): 
    for message in event['Records']: 
        process_message(message) 
    print("done")
def process_message(message): 
    try: 
        print(f"Processed message {message['body']}") 
        # TODO: Do interesting work based on the new message 
    except Exception as err: 
        print("An error occurred") 
        raise err
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using Ruby.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def lambda_handler(event:, context:) 
  event['Records'].each do |message| 
    process_message(message) 
  end 
  puts "done"
end
def process_message(message) 
  begin 
    puts "Processed message #{message['body']}" 
    # TODO: Do interesting work based on the new message 
Tutorial
1603

AWS Lambda
Developer Guide
  rescue StandardError => err 
    puts "An error occurred" 
    raise err 
  end
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SQS event with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::event::sqs::SqsEvent;
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
async fn function_handler(event: LambdaEvent<SqsEvent>) -> Result<(), Error> { 
    event.payload.records.iter().for_each(|record| { 
        // process the record 
        tracing::info!("Message body: {}", 
 record.body.as_deref().unwrap_or_default()) 
    }); 
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        // disable printing the name of the module in every log line. 
        .with_target(false) 
        // disabling time is handy because CloudWatch will add the ingestion 
 time. 
        .without_time() 
Tutorial
1604

AWS Lambda
Developer Guide
        .init(); 
    run(service_fn(function_handler)).await
}
To create a Node.js Lambda function
1.
Create a directory for the project, and then switch to that directory.
mkdir sqs-tutorial
cd sqs-tutorial
2.
Copy the sample JavaScript code into a new ﬁle named index.js.
3.
Create a deployment package using the following zip command.
zip function.zip index.js
4.
Create a Lambda function using the create-function AWS CLI command. For the role
parameter, enter the ARN of the execution role that you created earlier.
Note
The Lambda function and the Amazon SQS queue must be in the same AWS Region.
aws lambda create-function --function-name ProcessSQSRecord \
--zip-file fileb://function.zip --handler index.handler --runtime nodejs18.x \
--role arn:aws:iam::111122223333:role/lambda-sqs-role
Tutorial
1605

AWS Lambda
Developer Guide
Test the function
Invoke your Lambda function manually using the invoke AWS CLI command and a sample 
Amazon SQS event.
To invoke the Lambda function with a sample event
1.
Save the following JSON as a ﬁle named input.json. This JSON simulates an event that 
Amazon SQS might send to your Lambda function, where "body" contains the actual message 
from the queue. In this example, the message is "test".
Example Amazon SQS event
This is a test event—you don't need to change the message or the account number.
{ 
    "Records": [ 
        { 
            "messageId": "059f36b4-87a3-44ab-83d2-661975830a7d", 
            "receiptHandle": "AQEBwJnKyrHigUMZj6rYigCgxlaS3SLy0a...", 
            "body": "test", 
            "attributes": { 
                "ApproximateReceiveCount": "1", 
                "SentTimestamp": "1545082649183", 
                "SenderId": "AIDAIENQZJOLO23YVJ4VO", 
                "ApproximateFirstReceiveTimestamp": "1545082649185" 
            }, 
            "messageAttributes": {}, 
            "md5OfBody": "098f6bcd4621d373cade4e832627b4f6", 
            "eventSource": "aws:sqs", 
            "eventSourceARN": "arn:aws:sqs:us-east-1:111122223333:my-queue", 
Tutorial
1606

AWS Lambda
Developer Guide
            "awsRegion": "us-east-1" 
        } 
    ]
}
2.
Run the following invoke AWS CLI command. This command returns CloudWatch logs in the 
response. For more information about retrieving logs, see Access logs with the AWS CLI.
aws lambda invoke --function-name ProcessSQSRecord --payload file://input.json out 
 --log-type Tail \
--query 'LogResult' --output text --cli-binary-format raw-in-base64-out | base64 --
decode
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the 
default setting, run aws configure set cli-binary-format raw-in-base64-out. For 
more information, see AWS CLI supported global command line options in the AWS Command 
Line Interface User Guide for Version 2.
3.
Find the INFO log in the response. This is where the Lambda function logs the message body. 
You should see logs that look like this:
2023-09-11T22:45:04.271Z 348529ce-2211-4222-9099-59d07d837b60 INFO Processed 
 message test
2023-09-11T22:45:04.288Z 348529ce-2211-4222-9099-59d07d837b60 INFO done
Create an Amazon SQS queue
Create an Amazon SQS queue that the Lambda function can use as an event source. The Lambda 
function and the Amazon SQS queue must be in the same AWS Region.
Tutorial
1607

AWS Lambda
Developer Guide
To create a queue
1.
Open the Amazon SQS console.
2.
Choose Create queue.
3.
Enter a name for the queue. Leave all other options at the default settings.
4.
Choose Create queue.
After creating the queue, note down its ARN. You need this in the next step when you associate the 
queue with your Lambda function.
Conﬁgure the event source
Connect the Amazon SQS queue to your Lambda function by creating an event source mapping. 
The event source mapping reads the Amazon SQS queue and invokes your Lambda function when 
a new message is added.
To create a mapping between your Amazon SQS queue and your Lambda function, use the create-
event-source-mapping AWS CLI command. Example:
aws lambda create-event-source-mapping --function-name ProcessSQSRecord  --batch-size 
 10 \
--event-source-arn arn:aws:sqs:us-east-1:111122223333:my-queue
To get a list of your event source mappings, use the list-event-source-mappings command. 
Example:
aws lambda list-event-source-mappings --function-name ProcessSQSRecord
Tutorial
1608

AWS Lambda
Developer Guide
Send a test message
To send an Amazon SQS message to the Lambda function
1.
Open the Amazon SQS console.
2.
Choose the queue that you created earlier.
3.
Choose Send and receive messages.
4.
Under Message body, enter a test message, such as "this is a test message."
5.
Choose Send message.
Lambda polls the queue for updates. When there is a new message, Lambda invokes your function 
with this new event data from the queue. If the function handler returns without exceptions, 
Lambda considers the message successfully processed and begins reading new messages in the 
queue. After successfully processing a message, Lambda automatically deletes it from the queue. 
If the handler throws an exception, Lambda considers the batch of messages not successfully 
processed, and Lambda invokes the function with the same batch of messages.
Tutorial
1609

AWS Lambda
Developer Guide
Check the CloudWatch logs
To conﬁrm that the function processed the message
1.
Open the Functions page of the Lambda console.
2.
Choose the ProcessSQSRecord function.
3.
Choose Monitor.
4.
Choose View CloudWatch logs.
5.
In the CloudWatch console, choose the Log stream for the function.
6.
Find the INFO log. This is where the Lambda function logs the message body. You should see 
the message that you sent from the Amazon SQS queue. Example:
2023-09-11T22:49:12.730Z b0c41e9c-0556-5a8b-af83-43e59efeec71 INFO Processed 
 message this is a test message.
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
Tutorial
1610

AWS Lambda
Developer Guide
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the Amazon SQS queue
1.
Sign in to the AWS Management Console and open the Amazon SQS console at https:// 
console.aws.amazon.com/sqs/.
2.
Select the queue you created.
3.
Choose Delete.
4.
Enter confirm in the text input ﬁeld.
5.
Choose Delete.
Tutorial: Using a cross-account Amazon SQS queue as an event source
In this tutorial, you create a Lambda function that consumes messages from an Amazon Simple 
Queue Service (Amazon SQS) queue in a diﬀerent AWS account. This tutorial involves two AWS 
accounts: Account A refers to the account that contains your Lambda function, and Account B
refers to the account that contains the Amazon SQS queue.
Prerequisites
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
SQS cross-account tutorial
1611

AWS Lambda
Developer Guide
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Create the execution role (Account A)
In Account A, create an execution role that gives your function permission to access the required 
AWS resources.
To create an execution role
1.
Open the Roles page in the AWS Identity and Access Management (IAM) console.
2.
Choose Create role.
3.
Create a role with the following properties.
• Trusted entity – AWS Lambda
• Permissions – AWSLambdaSQSQueueExecutionRole
• Role name – cross-account-lambda-sqs-role
The AWSLambdaSQSQueueExecutionRole policy has the permissions that the function needs to 
read items from Amazon SQS and to write logs to Amazon CloudWatch Logs.
Create the function (Account A)
In Account A, create a Lambda function that processes your Amazon SQS messages. The Lambda 
function and the Amazon SQS queue must be in the same AWS Region.
The following Node.js 18 code example writes each message to a log in CloudWatch Logs.
Example index.mjs
export const handler = async function(event, context) { 
  event.Records.forEach(record => { 
    const { body } = record; 
    console.log(body); 
  }); 
SQS cross-account tutorial
1612

AWS Lambda
Developer Guide
  return {};
}
To create the function
Note
Following these steps creates a function in Node.js 18. For other languages, the steps are 
similar, but some details are diﬀerent.
1.
Save the code example as a ﬁle named index.mjs.
2.
Create a deployment package.
zip function.zip index.mjs
3.
Create the function using the create-function AWS Command Line Interface (AWS CLI) 
command.
aws lambda create-function --function-name CrossAccountSQSExample \
--zip-file fileb://function.zip --handler index.handler --runtime nodejs18.x \
--role arn:aws:iam::<AccountA_ID>:role/cross-account-lambda-sqs-role
Test the function (Account A)
In Account A, test your Lambda function manually using the invoke AWS CLI command and a 
sample Amazon SQS event.
If the handler returns normally without exceptions, Lambda considers the message to be 
successfully processed and begins reading new messages in the queue. After successfully 
processing a message, Lambda automatically deletes it from the queue. If the handler throws 
an exception, Lambda considers the batch of messages not successfully processed, and Lambda 
invokes the function with the same batch of messages.
1.
Save the following JSON as a ﬁle named input.txt.
{ 
    "Records": [ 
        { 
SQS cross-account tutorial
1613

AWS Lambda
Developer Guide
            "messageId": "059f36b4-87a3-44ab-83d2-661975830a7d", 
            "receiptHandle": "AQEBwJnKyrHigUMZj6rYigCgxlaS3SLy0a...", 
            "body": "test", 
            "attributes": { 
                "ApproximateReceiveCount": "1", 
                "SentTimestamp": "1545082649183", 
                "SenderId": "AIDAIENQZJOLO23YVJ4VO", 
                "ApproximateFirstReceiveTimestamp": "1545082649185" 
            }, 
            "messageAttributes": {}, 
            "md5OfBody": "098f6bcd4621d373cade4e832627b4f6", 
            "eventSource": "aws:sqs", 
            "eventSourceARN": "arn:aws:sqs:us-east-1:111122223333:example-queue", 
            "awsRegion": "us-east-1" 
        } 
    ]
}
The preceding JSON simulates an event that Amazon SQS might send to your Lambda 
function, where "body" contains the actual message from the queue.
2.
Run the following invoke AWS CLI command.
aws lambda invoke --function-name CrossAccountSQSExample \
--cli-binary-format raw-in-base64-out \
--payload file://input.txt outputfile.txt
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the 
default setting, run aws configure set cli-binary-format raw-in-base64-out. For 
more information, see AWS CLI supported global command line options in the AWS Command 
Line Interface User Guide for Version 2.
3.
Verify the output in the ﬁle outputfile.txt.
Create an Amazon SQS queue (Account B)
In Account B, create an Amazon SQS queue that the Lambda function in Account A can use as an 
event source. The Lambda function and the Amazon SQS queue must be in the same AWS Region.
To create a queue
1.
Open the Amazon SQS console.
SQS cross-account tutorial
1614

AWS Lambda
Developer Guide
2.
Choose Create queue.
3.
Create a queue with the following properties.
• Type – Standard
• Name – LambdaCrossAccountQueue
• Conﬁguration – Keep the default settings.
• Access policy – Choose Advanced. Paste in the following JSON policy:
JSON
{ 
   "Version": "2012-10-17", 
   "Id": "Queue1_Policy_UUID", 
   "Statement": [{ 
      "Sid":"Queue1_AllActions", 
      "Effect": "Allow", 
      "Principal": { 
         "AWS": [ 
            "arn:aws:iam::<AccountA_ID>:role/cross-account-lambda-sqs-role" 
         ] 
      }, 
      "Action": "sqs:*", 
      "Resource": "arn:aws:sqs:us-
east-1:<AccountB_ID>:LambdaCrossAccountQueue" 
    } 
  ]
}
This policy grants the Lambda execution role in Account A permissions to consume 
messages from this Amazon SQS queue.
4.
After creating the queue, record its Amazon Resource Name (ARN). You need this in the next 
step when you associate the queue with your Lambda function.
Conﬁgure the event source (Account A)
In Account A, create an event source mapping between the Amazon SQS queue in Account B and 
your Lambda function by running the following create-event-source-mapping AWS CLI 
command.
SQS cross-account tutorial
1615

AWS Lambda
Developer Guide
aws lambda create-event-source-mapping --function-name CrossAccountSQSExample --batch-
size 10 \
--event-source-arn arn:aws:sqs:us-east-1:<AccountB_ID>:LambdaCrossAccountQueue
To get a list of your event source mappings, run the following command.
aws lambda list-event-source-mappings --function-name CrossAccountSQSExample \
--event-source-arn arn:aws:sqs:us-east-1:<AccountB_ID>:LambdaCrossAccountQueue
Test the setup
You can now test the setup as follows:
1. In Account B, open the Amazon SQS console.
2. Choose LambdaCrossAccountQueue, which you created earlier.
3. Choose Send and receive messages.
4. Under Message body, enter a test message.
5. Choose Send message.
Your Lambda function in Account A should receive the message. Lambda will continue to poll the 
queue for updates. When there is a new message, Lambda invokes your function with this new 
event data from the queue. Your function runs and creates logs in Amazon CloudWatch. You can 
view the logs in the CloudWatch console.
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
In Account A, clean up your execution role and Lambda function.
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
SQS cross-account tutorial
1616

AWS Lambda
Developer Guide
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
In Account B, clean up the Amazon SQS queue.
To delete the Amazon SQS queue
1.
Sign in to the AWS Management Console and open the Amazon SQS console at https:// 
console.aws.amazon.com/sqs/.
2.
Select the queue you created.
3.
Choose Delete.
4.
Enter confirm in the text input ﬁeld.
5.
Choose Delete.
SQS cross-account tutorial
1617

AWS Lambda
Developer Guide
Orchestrating Lambda functions with Step Functions
Lambda functions that manage multiple tasks, implement retry logic, or contain branching logic 
are anti-patterns. Instead, we recommend writing Lambda functions that perform single tasks and 
using AWS Step Functions to orchestrate your application workﬂows.
For example, processing an order might require validating the order details, checking inventory 
levels, processing payment, and generating an invoice. Write separate Lambda functions for each 
task and use Step Functions to manage the workﬂow. Step Functions coordinates the ﬂow of data 
between your functions and handles errors at each step. This separation makes your workﬂows 
easier to visualize, modify, and maintain as they grow more complex.
When to use Step Functions with Lambda
The following scenarios are good examples of when to use Step Functions to orchestrate Lambda-
based applications.
• Sequential processing
• Complex error handling
• Conditional workﬂows and human approvals
• Parallel processing
Sequential processing
Sequential processing is when one task must complete before the next task can begin. For 
example, in an order processing system, payment processing can't begin until order validation is 
complete, and invoice generation must wait for payment conﬁrmation. Write separate Lambda 
functions for each task and use Step Functions to manage the sequence and handle data ﬂow 
between functions.
Anti-pattern example
A single Lambda function manages the entire order processing workﬂow by:
• Invoking other Lambda functions in sequence
• Parsing and validating responses from each function
• Implementing error handling and recovery logic
Step Functions
1618

AWS Lambda
Developer Guide
• Managing the ﬂow of data between functions
Recommended approach
Use two Lambda functions: one to validate the order and one to process the payment. Step 
Functions coordinates these functions by:
• Running tasks in the correct sequence
• Passing data between functions
• Implementing error handling at each step
• Using Choice states to ensure only valid orders proceed to payment
Example workﬂow graph
When to use Step Functions
1619

AWS Lambda
Developer Guide
Complex error handling
While Lambda provides retry capabilities for asynchronous invocations and event source mappings, 
Step Functions oﬀers more sophisticated error handling for complex workﬂows. You can conﬁgure 
automatic retries with exponential backoﬀ and set diﬀerent retry policies for diﬀerent types of 
errors. When retries are exhausted, use Catch to route errors to a fallback state. This is particularly 
useful when you need workﬂow-level error handling that coordinates multiple functions and 
services.
To learn more about handling Lambda function errors in a state machine, see Handling errors in
The AWS Step Functions Workshop.
Anti-pattern example
A single Lambda function handles all of the following:
• Attempts to call a payment processing service
• If the payment service is unavailable, the function waits and tries again later.
• Implements a custom exponential backoﬀ for the wait time
• After all attempts fail, catch the error and choose another ﬂow
Recommended approach
Use a single Lambda function focused solely on payment processing. Step Functions manages error 
handling by:
• Automatically retrying failed tasks with conﬁgurable backoﬀ periods
• Applying diﬀerent retry policies based on error types
• Routing diﬀerent types of errors to appropriate fallback states
• Maintaining error handling state and history
When to use Step Functions
1620

AWS Lambda
Developer Guide
Example workﬂow graph
Conditional workﬂows and human approvals
Use the Step Functions Choice state to route workﬂows based on function output and the
waitForTaskToken suﬃx to pause workﬂows for human decisions. For example, to process a credit 
limit increase request, use a Lambda function to evaluate risk factors. Then, use Step Functions to 
route high-risk requests to manual approval and low-risk requests to automatic approval.
To deploy an example workﬂow that uses a callback task token integration pattern, see Callback 
with Task Token in The AWS Step Functions Workshop.
Anti-pattern example
A single Lambda function manages a complex approval workﬂow by:
• Implementing nested conditional logic to evaluate credit requests
• Invoking diﬀerent approval functions based on request amounts
• Managing multiple approval paths and decision points
• Tracking the state of pending approvals
• Implementing timeout and notiﬁcation logic for approvals
When to use Step Functions
1621

AWS Lambda
Developer Guide
Recommended approach
Use three Lambda functions: one to evaluate the risk of each request, one to approve low-risk 
requests, and one to route high-risk requests to a manager for review. Step Functions manages the 
workﬂow by:
• Using Choice states to route requests based on amount and risk level
• Pausing execution while waiting for human approval
• Managing timeouts for pending approvals
• Providing visibility into the current state of each request
Example workﬂow graph
Parallel processing
Step Functions provides three ways to handle parallel processing:
When to use Step Functions
1622

AWS Lambda
Developer Guide
• The Parallel state executes multiple branches of your workﬂow simultaneously. Use this when 
you need to run diﬀerent functions in parallel, such as generating thumbnails while extracting 
image metadata.
• The Inline Map state processes arrays of data with up to 40 concurrent iterations. Use this for 
small to medium datasets where you need to perform the same operation on each item.
• The Distributed Map state handles large-scale parallel processing with up to 10,000 concurrent 
executions, supporting both JSON arrays and Amazon Simple Storage Service (Amazon S3) data 
sources. Use this when processing large datasets or when you need higher concurrency.
Anti-pattern example
A single Lambda function attempts to manage parallel processing by:
• Simultaneously invoking multiple image processing functions
• Implementing custom parallel execution logic
• Managing timeouts and error handling for each parallel task
• Collecting and aggregating results from all functions
Recommended approach
Use three Lambda functions: one to create a thumbnail image, one to add a watermark, and one to 
extract the metadata. Step Functions manages these functions by:
• Running all functions simultaneously using the Parallel  state
• Collecting results from each function into an ordered array
• Managing timeouts and error handling across all parallel executions
• Proceeding only when all parallel branches complete
When to use Step Functions
1623

AWS Lambda
Developer Guide
Example workﬂow graph
When not to use Step Functions with Lambda
Not all Lambda-based applications beneﬁt from using Step Functions. Consider these scenarios 
when choosing your application architecture.
• Simple applications
• Complex data processing
• CPU-intensive workloads
Simple applications
For applications that don't require complex orchestration, using Step Functions might add 
unnecessary complexity. For example, if you're simply processing messages from an Amazon 
SQS queue or responding to Amazon EventBridge events, you can conﬁgure these services to 
invoke your Lambda functions directly. Similarly, if your application consists of only one or two 
Lambda functions with straightforward error handling, direct Lambda invocation or event-driven 
architectures might be simpler to deploy and maintain.
When not to use Step Functions
1624

AWS Lambda
Developer Guide
Complex data processing
You can use the Step Functions Distributed Map state to concurrently process large Amazon 
S3 datasets with Lambda functions. This is eﬀective for many large-scale parallel workloads, 
including processing semi-structured data like JSON or CSV ﬁles. However, for more complex data 
transformations or advanced analytics, consider these alternatives:
• Data transformation pipelines: Use AWS Glue for ETL jobs that process structured or semi-
structured data from multiple sources. AWS Glue is particularly useful when you need built-in 
data catalog and schema management capabilities.
• Data analytics: Use Amazon EMR for petabyte-scale data analytics, especially when you need 
Apache Hadoop ecosystem tools or for machine learning workloads that exceed Lambda's
memory limits.
CPU-intensive workloads
While Step Functions can orchestrate CPU-intensive tasks, Lambda functions may not be suitable 
for these workloads due to their limited CPU resources. For computationally intensive operations 
within your workﬂows, consider these alternatives:
• Container orchestration: Use Step Functions to manage Amazon Elastic Container Service 
(Amazon ECS) tasks for more consistent and scalable compute resources.
• Batch processing: Integrate AWS Batch with Step Functions for managing compute-intensive 
batch jobs that require sustained CPU usage.
When not to use Step Functions
1625

AWS Lambda
Developer Guide
Invoke a Lambda function with Amazon S3 batch events
You can use Amazon S3 batch operations to invoke a Lambda function on a large set of Amazon 
S3 objects. Amazon S3 tracks the progress of batch operations, sends notiﬁcations, and stores a 
completion report that shows the status of each action.
To run a batch operation, you create an Amazon S3 batch operations job. When you create the job, 
you provide a manifest (the list of objects) and conﬁgure the action to perform on those objects.
When the batch job starts, Amazon S3 invokes the Lambda function synchronously for each object 
in the manifest. The event parameter includes the names of the bucket and the object.
The following example shows the event that Amazon S3 sends to the Lambda function for an 
object that is named customerImage1.jpg in the amzn-s3-demo-bucket bucket.
Example Amazon S3 batch request event
{
"invocationSchemaVersion": "1.0", 
    "invocationId": "YXNkbGZqYWRmaiBhc2RmdW9hZHNmZGpmaGFzbGtkaGZza2RmaAo", 
    "job": { 
        "id": "f3cc4f60-61f6-4a2b-8a21-d07600c373ce" 
    }, 
    "tasks": [ 
        { 
            "taskId": "dGFza2lkZ29lc2hlcmUK", 
            "s3Key": "customerImage1.jpg", 
            "s3VersionId": "1", 
            "s3BucketArn": "arn:aws:s3:::amzn-s3-demo-bucket" 
        } 
    ]   
}
Your Lambda function must return a JSON object with the ﬁelds as shown in the following 
example. You can copy the invocationId and taskId from the event parameter. You can return 
a string in the resultString. Amazon S3 saves the resultString values in the completion 
report.
Example Amazon S3 batch request response
S3 Batch
1626

AWS Lambda
Developer Guide
{ 
  "invocationSchemaVersion": "1.0", 
  "treatMissingKeysAs" : "PermanentFailure", 
  "invocationId" : "YXNkbGZqYWRmaiBhc2RmdW9hZHNmZGpmaGFzbGtkaGZza2RmaAo", 
  "results": [ 
    { 
      "taskId": "dGFza2lkZ29lc2hlcmUK", 
      "resultCode": "Succeeded", 
      "resultString": "[\"Alice\", \"Bob\"]" 
    } 
  ]
} 
   
Invoking Lambda functions from Amazon S3 batch operations
You can invoke the Lambda function with an unqualiﬁed or qualiﬁed function ARN. If you want 
to use the same function version for the entire batch job, conﬁgure a speciﬁc function version in 
the FunctionARN parameter when you create your job. If you conﬁgure an alias or the $LATEST 
qualiﬁer, the batch job immediately starts calling the new version of the function if the alias or 
$LATEST is updated during the job execution.
Note that you can't reuse an existing Amazon S3 event-based function for batch operations. This 
is because the Amazon S3 batch operation passes a diﬀerent event parameter to the Lambda 
function and expects a return message with a speciﬁc JSON structure.
In the resource-based policy that you create for the Amazon S3 batch job, ensure that you set 
permission for the job to invoke your Lambda function.
In the execution role for the function, set a trust policy for Amazon S3 to assume the role when it 
runs your function.
If your function uses the AWS SDK to manage Amazon S3 resources, you need to add Amazon S3 
permissions in the execution role.
When the job runs, Amazon S3 starts multiple function instances to process the Amazon S3 objects 
in parallel, up to the concurrency limit of the function. Amazon S3 limits the initial ramp-up of 
instances to avoid excess cost for smaller jobs.
If the Lambda function returns a TemporaryFailure response code, Amazon S3 retries the 
operation.
Invoking Lambda functions from Amazon S3 batch operations
1627

AWS Lambda
Developer Guide
For more information about Amazon S3 batch operations, see Performing batch operations in the
Amazon S3 Developer Guide.
For an example of how to use a Lambda function in Amazon S3 batch operations, see Invoking a 
Lambda function from Amazon S3 batch operations in the Amazon S3 Developer Guide.
Invoking Lambda functions from Amazon S3 batch operations
1628

AWS Lambda
Developer Guide
Invoking Lambda functions with Amazon SNS notiﬁcations
You can use a Lambda function to process Amazon Simple Notiﬁcation Service (Amazon SNS) 
notiﬁcations. Amazon SNS supports Lambda functions as a target for messages sent to a topic. You 
can subscribe your function to topics in the same account or in other AWS accounts. For a detailed 
walkthrough, see the section called “Tutorial”.
Lambda supports SNS triggers for standard SNS topics only. FIFO topics aren't supported.
Lambda processes SNS messages asynchronously by queuing the messages and handling retries. 
If Amazon SNS can't reach Lambda or the message is rejected, Amazon SNS retries at increasing 
intervals over several hours. For details, see Reliability in the Amazon SNS FAQs.
Warning
Lambda asynchronous invocations process each event at least once, and duplicate 
processing of records can occur. To avoid potential issues related to duplicate events, we 
strongly recommend that you make your function code idempotent. To learn more, see 
How do I make my Lambda function idempotent in the AWS Knowledge Center.
Topics
• Adding an Amazon SNS topic trigger for a Lambda function using the console
• Manually adding an Amazon SNS topic trigger for a Lambda function
• Sample SNS event shape
• Tutorial: Using AWS Lambda with Amazon Simple Notiﬁcation Service
Adding an Amazon SNS topic trigger for a Lambda function using the 
console
To add an SNS topic as a trigger for a Lambda function, the easiest way is to use the Lambda 
console. When you add the trigger via the console, Lambda automatically sets up the necessary 
permissions and subscriptions to start receiving events from the SNS topic.
To add an SNS topic as a trigger for a Lambda function (console)
1.
Open the Functions page of the Lambda console.
SNS
1629

AWS Lambda
Developer Guide
2.
Choose the name of a function you want to add the trigger for.
3.
Choose Conﬁguration, and then choose Triggers.
4.
Choose Add trigger.
5.
Under Trigger conﬁguration, in the dropdown menu, choose SNS.
6.
For SNS topic, choose the SNS topic to subscribe to.
Manually adding an Amazon SNS topic trigger for a Lambda function
To set up an SNS trigger for a Lambda function manually, you need to complete the following 
steps:
• Deﬁne a resource-based policy for your function to allow SNS to invoke it.
• Subscribe your Lambda function to the Amazon SNS topic.
Note
If your SNS topic and your Lambda function are in diﬀerent AWS accounts, you also need 
to grant extra permissions to allow cross-account subscriptions to the SNS topic. For 
more information, see Grant cross-account permission for Amazon SNS subscription.
You can use the AWS Command Line Interface (AWS CLI) to complete both of these steps. First, 
to deﬁne a resource-based policy for a Lambda function that allows SNS invocations, use the 
following AWS CLI command. Be sure to replace the value of --function-name with your 
Lambda function name, and the value of --source-arn with your SNS topic ARN.
aws lambda add-permission --function-name example-function \ 
    --source-arn arn:aws:sns:us-east-1:123456789012:sns-topic-for-lambda \ 
    --statement-id function-with-sns --action "lambda:InvokeFunction" \ 
    --principal sns.amazonaws.com
To subscribe your function to the SNS topic, use the following AWS CLI command. Replace the 
value of --topic-arn with your SNS topic ARN, and the value of --notification-endpoint
with your Lambda function ARN.
aws sns subscribe --protocol lambda \ 
    --region us-east-1 \ 
Manually adding an Amazon SNS topic trigger for a Lambda function
1630

AWS Lambda
Developer Guide
    --topic-arn arn:aws:sns:us-east-1:123456789012:sns-topic-for-lambda \ 
    --notification-endpoint arn:aws:lambda:us-east-1:123456789012:function:example-
function
Sample SNS event shape
Amazon SNS invokes your function asynchronously with an event that contains a message and 
metadata.
Example Amazon SNS message event
{ 
  "Records": [ 
    { 
      "EventVersion": "1.0", 
      "EventSubscriptionArn": "arn:aws:sns:us-east-1:123456789012:sns-lambda:21be56ed-
a058-49f5-8c98-aedd2564c486", 
      "EventSource": "aws:sns", 
      "Sns": { 
        "SignatureVersion": "1", 
        "Timestamp": "2019-01-02T12:45:07.000Z", 
        "Signature": "tcc6faL2yUC6dgZdmrwh1Y4cGa/ebXEkAi6RibDsvpi+tE/1+82j...65r==", 
        "SigningCertURL": "https://sns.us-east-1.amazonaws.com/
SimpleNotificationService-ac565b8b1a6c5d002d285f9598aa1d9b.pem", 
        "MessageId": "95df01b4-ee98-5cb9-9903-4c221d41eb5e", 
        "Message": "Hello from SNS!", 
        "MessageAttributes": { 
          "Test": { 
            "Type": "String", 
            "Value": "TestString" 
          }, 
          "TestBinary": { 
            "Type": "Binary", 
            "Value": "TestBinary" 
          } 
        }, 
        "Type": "Notification", 
        "UnsubscribeUrl": "https://sns.us-east-1.amazonaws.com/?
Action=Unsubscribe&amp;SubscriptionArn=arn:aws:sns:us-east-1:123456789012:test-
lambda:21be56ed-a058-49f5-8c98-aedd2564c486", 
        "TopicArn":"arn:aws:sns:us-east-1:123456789012:sns-lambda", 
        "Subject": "TestInvoke" 
      } 
Sample SNS event shape
1631

AWS Lambda
Developer Guide
    } 
  ]
}
Tutorial: Using AWS Lambda with Amazon Simple Notiﬁcation Service
In this tutorial, you use a Lambda function in one AWS account to subscribe to an Amazon Simple 
Notiﬁcation Service (Amazon SNS) topic in a separate AWS account. When you publish messages to 
your Amazon SNS topic, your Lambda function reads the contents of the message and outputs it 
to Amazon CloudWatch Logs. To complete this tutorial, you use the AWS Command Line Interface 
(AWS CLI).
To complete this tutorial, you perform the following steps:
• In account A, create an Amazon SNS topic.
• In account B, create a Lambda function that will read messages from the topic.
• In account B, create a subscription to the topic.
• Publish messages to the Amazon SNS topic in account A and conﬁrm that the Lambda function 
in account B outputs them to CloudWatch Logs.
By completing these steps, you will learn how to conﬁgure an Amazon SNS topic to invoke a 
Lambda function. You will also learn how to create an AWS Identity and Access Management (IAM) 
policy that gives permission for a resource in another AWS account to invoke Lambda.
In the tutorial, you use two separate AWS accounts. The AWS CLI commands illustrate this by using 
two named proﬁles called accountA and accountB, each conﬁgured for use with a diﬀerent AWS 
Tutorial
1632

AWS Lambda
Developer Guide
account. To learn how to conﬁgure the AWS CLI to use diﬀerent proﬁles, see Conﬁguration and 
credential ﬁle settings in the AWS Command Line Interface User Guide for Version 2. Be sure to 
conﬁgure the same default AWS Region for both proﬁles.
If the AWS CLI proﬁles you create for the two AWS accounts use diﬀerent names, or if you use the 
default proﬁle and one named proﬁle, modify the AWS CLI commands in the following steps as 
needed.
Prerequisites
Install the AWS Command Line Interface
If you have not yet installed the AWS Command Line Interface, follow the steps at Installing or 
updating the latest version of the AWS CLI to install it.
The tutorial requires a command line terminal or shell to run commands. In Linux and macOS, use 
your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux.
Create an Amazon SNS topic (account A)
To create the topic
•
In account A, create an Amazon SNS standard topic using the following AWS CLI command.
Tutorial
1633

AWS Lambda
Developer Guide
aws sns create-topic --name sns-topic-for-lambda --profile accountA
You should see output similar to the following.
{ 
    "TopicArn": "arn:aws:sns:us-west-2:123456789012:sns-topic-for-lambda"
}
Make a note of the Amazon Resource Name (ARN) of your topic. You’ll need it later in the 
tutorial when you add permissions to your Lambda function to subscribe to the topic.
Create a function execution role (account B)
An execution role is an IAM role that grants a Lambda function permission to access AWS services 
and resources. Before you create your function in account B, you create a role that gives the 
function basic permissions to write logs to CloudWatch Logs. We’ll add the permissions to read 
from your Amazon SNS topic in a later step.
To create an execution role
1.
In account B open the roles page in the IAM console.
2.
Choose Create role.
3.
For Trusted entity type, choose AWS service.
4.
For Use case, choose Lambda.
5.
Choose Next.
6.
Add a basic permissions policy to the role by doing the following:
a.
In the Permissions policies search box, enter AWSLambdaBasicExecutionRole.
Tutorial
1634

AWS Lambda
Developer Guide
b.
Choose Next.
7.
Finalize the role creation by doing the following:
a.
Under Role details, enter lambda-sns-role for Role name.
b.
Choose Create role.
Create a Lambda function (account B)
Create a Lambda function that processes your Amazon SNS messages. The function code logs the 
message contents of each record to Amazon CloudWatch Logs.
This tutorial uses the Node.js 18.x runtime, but we've also provided example code in other runtime 
languages. You can select the tab in the following box to see code for the runtime you're interested 
in. The JavaScript code you'll use in this step is in the ﬁrst example shown in the JavaScript tab.
.NET
SDK for .NET
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using .NET.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
using Amazon.Lambda.Core;
using Amazon.Lambda.SNSEvents;
Tutorial
1635

AWS Lambda
Developer Guide
// Assembly attribute to enable the Lambda function's JSON input to be converted 
 into a .NET class.
[assembly: 
 LambdaSerializer(typeof(Amazon.Lambda.Serialization.SystemTextJson.DefaultLambdaJsonSeri
namespace SnsIntegration;
public class Function
{ 
    public async Task FunctionHandler(SNSEvent evnt, ILambdaContext context) 
    { 
        foreach (var record in evnt.Records) 
        { 
            await ProcessRecordAsync(record, context); 
        } 
        context.Logger.LogInformation("done"); 
    } 
    private async Task ProcessRecordAsync(SNSEvent.SNSRecord record, 
 ILambdaContext context) 
    { 
        try 
        { 
            context.Logger.LogInformation($"Processed record 
 {record.Sns.Message}"); 
            // TODO: Do interesting work based on the new message 
            await Task.CompletedTask; 
        } 
        catch (Exception e) 
        { 
            //You can use Dead Letter Queue to handle failures. By configuring a 
 Lambda DLQ. 
            context.Logger.LogError($"An error occurred"); 
            throw; 
        } 
    }
}
Tutorial
1636

AWS Lambda
Developer Guide
Go
SDK for Go V2
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using Go.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package main
import ( 
 "context" 
 "fmt" 
 "github.com/aws/aws-lambda-go/events" 
 "github.com/aws/aws-lambda-go/lambda"
)
func handler(ctx context.Context, snsEvent events.SNSEvent) { 
 for _, record := range snsEvent.Records { 
  processMessage(record) 
 } 
 fmt.Println("done")
}
func processMessage(record events.SNSEventRecord) { 
 message := record.SNS.Message 
 fmt.Printf("Processed message: %s\n", message) 
 // TODO: Process your record here
}
func main() { 
 lambda.Start(handler)
}
Tutorial
1637

AWS Lambda
Developer Guide
Java
SDK for Java 2.x
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using Java.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
package example;
import com.amazonaws.services.lambda.runtime.Context;
import com.amazonaws.services.lambda.runtime.LambdaLogger;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.SNSEvent;
import com.amazonaws.services.lambda.runtime.events.SNSEvent.SNSRecord;
import java.util.Iterator;
import java.util.List;
public class SNSEventHandler implements RequestHandler<SNSEvent, Boolean> { 
    LambdaLogger logger; 
    @Override 
    public Boolean handleRequest(SNSEvent event, Context context) { 
        logger = context.getLogger(); 
        List<SNSRecord> records = event.getRecords(); 
        if (!records.isEmpty()) { 
            Iterator<SNSRecord> recordsIter = records.iterator(); 
            while (recordsIter.hasNext()) { 
                processRecord(recordsIter.next()); 
            } 
        } 
        return Boolean.TRUE; 
    } 
    public void processRecord(SNSRecord record) { 
Tutorial
1638

AWS Lambda
Developer Guide
        try { 
            String message = record.getSNS().getMessage(); 
            logger.log("message: " + message); 
        } catch (Exception e) { 
            throw new RuntimeException(e); 
        } 
    }
}
JavaScript
SDK for JavaScript (v3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using JavaScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
exports.handler = async (event, context) => { 
  for (const record of event.Records) { 
    await processMessageAsync(record); 
  } 
  console.info("done");
};
async function processMessageAsync(record) { 
  try { 
    const message = JSON.stringify(record.Sns.Message); 
    console.log(`Processed message ${message}`); 
    await Promise.resolve(1); //Placeholder for actual async work 
  } catch (err) { 
    console.error("An error occurred"); 
Tutorial
1639

AWS Lambda
Developer Guide
    throw err; 
  }
}
Consuming an SNS event with Lambda using TypeScript.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
import { SNSEvent, Context, SNSHandler, SNSEventRecord } from "aws-lambda";
export const functionHandler: SNSHandler = async ( 
  event: SNSEvent, 
  context: Context
): Promise<void> => { 
  for (const record of event.Records) { 
    await processMessageAsync(record); 
  } 
  console.info("done");
};
async function processMessageAsync(record: SNSEventRecord): Promise<any> { 
  try { 
    const message: string = JSON.stringify(record.Sns.Message); 
    console.log(`Processed message ${message}`); 
    await Promise.resolve(1); //Placeholder for actual async work 
  } catch (err) { 
    console.error("An error occurred"); 
    throw err; 
  }
}
PHP
SDK for PHP
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Tutorial
1640

AWS Lambda
Developer Guide
Consuming an SNS event with Lambda using PHP.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
<?php
/*  
Since native PHP support for AWS Lambda is not available, we are utilizing Bref's 
 PHP functions runtime for AWS Lambda.
For more information on Bref's PHP runtime for Lambda, refer to: https://bref.sh/
docs/runtimes/function
Another approach would be to create a custom runtime.  
A practical example can be found here: https://aws.amazon.com/blogs/apn/aws-
lambda-custom-runtime-for-php-a-practical-example/
*/
// Additional composer packages may be required when using Bref or any other PHP 
 functions runtime.
// require __DIR__ . '/vendor/autoload.php';
use Bref\Context\Context;
use Bref\Event\Sns\SnsEvent;
use Bref\Event\Sns\SnsHandler;
class Handler extends SnsHandler
{ 
    public function handleSns(SnsEvent $event, Context $context): void 
    { 
        foreach ($event->getRecords() as $record) { 
            $message = $record->getMessage(); 
            // TODO: Implement your custom processing logic here 
            // Any exception thrown will be logged and the invocation will be 
 marked as failed 
            echo "Processed Message: $message" . PHP_EOL; 
        } 
    }
}
return new Handler();
Tutorial
1641

AWS Lambda
Developer Guide
Python
SDK for Python (Boto3)
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using Python.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def lambda_handler(event, context): 
    for record in event['Records']: 
        process_message(record) 
    print("done")
def process_message(record): 
    try: 
        message = record['Sns']['Message'] 
        print(f"Processed message {message}") 
        # TODO; Process your record here 
         
    except Exception as e: 
        print("An error occurred") 
        raise e
Ruby
SDK for Ruby
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Tutorial
1642

AWS Lambda
Developer Guide
Consuming an SNS event with Lambda using Ruby.
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
def lambda_handler(event:, context:) 
  event['Records'].map { |record| process_message(record) }
end
def process_message(record) 
  message = record['Sns']['Message'] 
  puts("Processing message: #{message}")
rescue StandardError => e 
  puts("Error processing message: #{e}") 
  raise
end
Rust
SDK for Rust
Note
There's more on GitHub. Find the complete example and learn how to set up and run 
in the Serverless examples repository.
Consuming an SNS event with Lambda using Rust.
// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0
use aws_lambda_events::event::sns::SnsEvent;
use aws_lambda_events::sns::SnsRecord;
use lambda_runtime::{run, service_fn, Error, LambdaEvent};
use tracing::info;
// Built with the following dependencies:
//  aws_lambda_events = { version = "0.10.0", default-features = false, features 
 = ["sns"] }
//  lambda_runtime = "0.8.1"
//  tokio = { version = "1", features = ["macros"] }
Tutorial
1643

AWS Lambda
Developer Guide
//  tracing = { version = "0.1", features = ["log"] }
//  tracing-subscriber = { version = "0.3", default-features = false, features = 
 ["fmt"] }
async fn function_handler(event: LambdaEvent<SnsEvent>) -> Result<(), Error> { 
    for event in event.payload.records { 
        process_record(&event)?; 
    } 
     
    Ok(())
}
fn process_record(record: &SnsRecord) -> Result<(), Error> { 
    info!("Processing SNS Message: {}", record.sns.message); 
    // Implement your record handling code here. 
    Ok(())
}
#[tokio::main]
async fn main() -> Result<(), Error> { 
    tracing_subscriber::fmt() 
        .with_max_level(tracing::Level::INFO) 
        .with_target(false) 
        .without_time() 
        .init(); 
    run(service_fn(function_handler)).await
}
To create the function
1.
Create a directory for the project, and then switch to that directory.
mkdir sns-tutorial
cd sns-tutorial
2.
Copy the sample JavaScript code into a new ﬁle named index.js.
3.
Create a deployment package using the following zip command.
Tutorial
1644

AWS Lambda
Developer Guide
zip function.zip index.js
4.
Run the following AWS CLI command to create your Lambda function in account B.
aws lambda create-function --function-name Function-With-SNS \ 
    --zip-file fileb://function.zip --handler index.handler --runtime nodejs18.x \ 
    --role arn:aws:iam::<AccountB_ID>:role/lambda-sns-role  \ 
    --timeout 60 --profile accountB
You should see output similar to the following.
{ 
    "FunctionName": "Function-With-SNS", 
    "FunctionArn": "arn:aws:lambda:us-west-2:123456789012:function:Function-With-
SNS", 
    "Runtime": "nodejs18.x", 
    "Role": "arn:aws:iam::123456789012:role/lambda_basic_role", 
    "Handler": "index.handler", 
    ... 
    "RuntimeVersionConfig": { 
        "RuntimeVersionArn": "arn:aws:lambda:us-
west-2::runtime:7d5f06b69c951da8a48b926ce280a9daf2e8bb1a74fc4a2672580c787d608206" 
    }
}
5.
Record the Amazon Resource Name (ARN) of your function. You’ll need it later in the tutorial 
when you add permissions to allow Amazon SNS to invoke your function.
Add permissions to function (account B)
Tutorial
1645

AWS Lambda
Developer Guide
For Amazon SNS to invoke your function, you need to grant it permission in a statement on a
resource-based policy. You add this statement using the AWS CLI add-permission command.
To grant Amazon SNS permission to invoke your function
•
In account B, run the following AWS CLI command using the ARN for your Amazon SNS topic 
you recorded earlier.
aws lambda add-permission --function-name Function-With-SNS \ 
    --source-arn arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-lambda \ 
    --statement-id function-with-sns --action "lambda:InvokeFunction" \ 
    --principal sns.amazonaws.com --profile accountB
You should see output similar to the following.
{ 
    "Statement": "{\"Condition\":{\"ArnLike\":{\"AWS:SourceArn\": 
      \"arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-lambda\"}}, 
      \"Action\":[\"lambda:InvokeFunction\"], 
      \"Resource\":\"arn:aws:lambda:us-east-1:<AccountB_ID>:function:Function-With-
SNS\", 
      \"Effect\":\"Allow\",\"Principal\":{\"Service\":\"sns.amazonaws.com\"}, 
      \"Sid\":\"function-with-sns\"}"
}
Note
If the account with the Amazon SNS topic is hosted in an opt-in AWS Region, you 
need to specify the region in the principal. For example, if you're working with an 
Amazon SNS topic in the Asia Paciﬁc (Hong Kong) region, you need to specify sns.ap-
east-1.amazonaws.com instead of sns.amazonaws.com for the principal.
Tutorial
1646

AWS Lambda
Developer Guide
Grant cross-account permission for Amazon SNS subscription (account A)
For your Lambda function in account B to subscribe to the Amazon SNS topic you created in
account A, you need to grant permission for account B to subscribe to your topic. You grant this 
permission using the AWS CLI add-permission command.
To grant permission for account B to subscribe to the topic
•
In account A, run the following AWS CLI command. Use the ARN for the Amazon SNS topic you 
recorded earlier.
aws sns add-permission --label lambda-access --aws-account-id <AccountB_ID> \ 
    --topic-arn arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-lambda \   
    --action-name Subscribe ListSubscriptionsByTopic --profile accountA
Create a subscription (account B)
In account B, you now subscribe your Lambda function to the Amazon SNS topic you created at 
the beginning of the tutorial in account A. When a message is sent to this topic (sns-topic-for-
lambda), Amazon SNS invokes your Lambda function Function-With-SNS in account B.
Tutorial
1647

AWS Lambda
Developer Guide
To create a subscription
•
In account B, run the following AWS CLI command. Use your default region you created your 
topic in and the ARNs for your topic and Lambda function.
aws sns subscribe --protocol lambda \ 
    --region us-east-1 \ 
    --topic-arn arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-lambda \ 
    --notification-endpoint arn:aws:lambda:us-
east-1:<AccountB_ID>:function:Function-With-SNS \ 
    --profile accountB
You should see output similar to the following.
{ 
    "SubscriptionArn": "arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-
lambda:5d906xxxx-7c8x-45dx-a9dx-0484e31c98xx"
}
Publish messages to topic (account A and account B)
Now that your Lambda function in account B is subscribed to your Amazon SNS topic in account A, 
it’s time to test your setup by publishing messages to your topic. To conﬁrm that Amazon SNS has 
invoked your Lambda function, you use CloudWatch Logs to view your function’s output.
To publish a message to your topic and view your function's output
1.
Enter Hello World into a text ﬁle and save it as message.txt.
2.
From the same directory you saved your text ﬁle in, run the following AWS CLI command in
account A. Use the ARN for your own topic.
Tutorial
1648

AWS Lambda
Developer Guide
aws sns publish --message file://message.txt --subject Test \ 
    --topic-arn arn:aws:sns:us-east-1:<AccountA_ID>:sns-topic-for-lambda \ 
    --profile accountA
This will return a message ID with a unique identiﬁer, indicating that Amazon SNS has 
accepted the message. Amazon SNS then attempts to deliver the message to the topic’s 
subscribers. To conﬁrm that Amazon SNS has invoked your Lambda function, use CloudWatch 
Logs to view your function’s output:
3.
In account B, open the Log groups page of the Amazon CloudWatch console.
4.
Choose the log group for your function (/aws/lambda/Function-With-SNS).
5.
Choose the most recent log stream.
6.
If your function was correctly invoked, you’ll see output similar to the following showing the 
contents of the message you published to your topic.
2023-07-31T21:42:51.250Z c1cba6b8-ade9-4380-aa32-d1a225da0e48 INFO Processed 
 message Hello World
2023-07-31T21:42:51.250Z c1cba6b8-ade9-4380-aa32-d1a225da0e48 INFO done
Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
In Account A, clean up your Amazon SNS topic.
To delete the Amazon SNS topic
1.
Open the Topics page of the Amazon SNS console.
2.
Select the topic you created.
3.
Choose Delete.
4.
Enter delete me in the text input ﬁeld.
5.
Choose Delete.
In Account B, clean up your execution role, Lambda function, and Amazon SNS subscription.
Tutorial
1649

AWS Lambda
Developer Guide
To delete the execution role
1.
Open the Roles page of the IAM console.
2.
Select the execution role that you created.
3.
Choose Delete.
4.
Enter the name of the role in the text input ﬁeld and choose Delete.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
To delete the Amazon SNS subscription
1.
Open the Subscriptions page of the Amazon SNS console.
2.
Select the subscription you created.
3.
Choose Delete, Delete.
Tutorial
1650