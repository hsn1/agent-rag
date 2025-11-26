# Best practices for working with AWS Lambda functions

AWS Lambda
Developer Guide
Best practices for working with AWS Lambda functions
The following are recommended best practices for using AWS Lambda:
Topics
• Function code
• Function conﬁguration
• Function scalability
• Metrics and alarms
• Working with streams
• Security best practices
Function code
• Take advantage of execution environment reuse to improve the performance of your 
function. Initialize SDK clients and database connections outside of the function handler, and 
cache static assets locally in the /tmp directory. Subsequent invocations processed by the same 
instance of your function can reuse these resources. This saves cost by reducing function run 
time.
To avoid potential data leaks across invocations, don’t use the execution environment to store 
user data, events, or other information with security implications. If your function relies on a 
mutable state that can’t be stored in memory within the handler, consider creating a separate 
function or separate versions of a function for each user.
• Use a keep-alive directive to maintain persistent connections. Lambda purges idle connections 
over time. Attempting to reuse an idle connection when invoking a function will result in a 
connection error. To maintain your persistent connection, use the keep-alive directive associated 
with your runtime. For an example, see Reusing Connections with Keep-Alive in Node.js.
• Use environment variables to pass operational parameters to your function. For example, if 
you are writing to an Amazon S3 bucket, instead of hard-coding the bucket name you are writing 
to, conﬁgure the bucket name as an environment variable.
• Avoid using recursive invocations in your Lambda function, where the function invokes itself or 
initiates a process that may invoke the function again. This could lead to unintended volume of 
Function code
1052

AWS Lambda
Developer Guide
function invocations and escalated costs. If you see an unintended volume of invocations, set the 
function reserved concurrency to 0 immediately to throttle all invocations to the function, while 
you update the code.
• Do not use non-documented, non-public APIs in your Lambda function code. For AWS Lambda 
managed runtimes, Lambda periodically applies security and functional updates to Lambda's 
internal APIs. These internal API updates may be backwards-incompatible, leading to unintended 
consequences such as invocation failures if your function has a dependency on these non-public 
APIs. See the API reference for a list of publicly available APIs.
• Write idempotent code. Writing idempotent code for your functions ensures that duplicate 
events are handled the same way. Your code should properly validate events and gracefully 
handle duplicate events. For more information, see How do I make my Lambda function 
idempotent?.
For language-speciﬁc code best practices, refer to the following sections:
• the section called “Best practices”
• the section called “Best practices”
• the section called “Code best practices for Python Lambda functions”
• the section called “Code best practices for Ruby Lambda functions”
• the section called “Code best practices for Java Lambda functions”
• the section called “Code best practices for Go Lambda functions”
• the section called “Code best practices for C# Lambda functions”
• the section called “Code best practices for Rust Lambda functions”
Function conﬁguration
• Performance testing your Lambda function is a crucial part in ensuring you pick the optimum 
memory size conﬁguration. Any increase in memory size triggers an equivalent increase in CPU 
available to your function. The memory usage for your function is determined per-invoke and 
can be viewed in Amazon CloudWatch. On each invoke a REPORT: entry will be made, as shown 
below:
REPORT RequestId: 3604209a-e9a3-11e6-939a-754dd98c7be3 Duration: 12.34 ms Billed 
 Duration: 100 ms Memory Size: 128 MB Max Memory Used: 18 MB
Function conﬁguration
1053

AWS Lambda
Developer Guide
By analyzing the Max Memory Used: ﬁeld, you can determine if your function needs more 
memory or if you over-provisioned your function's memory size.
To ﬁnd the right memory conﬁguration for your functions, we recommend using the open 
source AWS Lambda Power Tuning project. For more information, see AWS Lambda Power 
Tuning on GitHub.
To optimize function performance, we also recommend deploying libraries that can leverage 
Advanced Vector Extensions 2 (AVX2). This allows you to process demanding workloads, 
including machine learning inferencing, media processing, high performance computing (HPC), 
scientiﬁc simulations, and ﬁnancial modeling. For more information, see  Creating faster AWS 
Lambda functions with AVX2.
• Load test your Lambda function to determine an optimum timeout value. It is important to 
analyze how long your function runs so that you can better determine any problems with a 
dependency service that may increase the concurrency of the function beyond what you expect. 
This is especially important when your Lambda function makes network calls to resources that 
may not handle Lambda's scaling. For more information about load testing your application, see 
Distributed Load Testing on AWS.
• Use most-restrictive permissions when setting IAM policies. Understand the resources and 
operations your Lambda function needs, and limit the execution role to these permissions. For 
more information, see Managing permissions in AWS Lambda.
• Be familiar with Lambda quotas. Payload size, ﬁle descriptors and /tmp space are often 
overlooked when determining runtime resource limits.
• Delete Lambda functions that you are no longer using. By doing so, the unused functions won't 
needlessly count against your deployment package size limit.
• If you are using Amazon Simple Queue Service as an event source, make sure the value of the 
function's expected invocation time does not exceed the Visibility Timeout value on the queue. 
This applies both to CreateFunction and UpdateFunctionConﬁguration.
• In the case of CreateFunction, AWS Lambda will fail the function creation process.
• In the case of UpdateFunctionConﬁguration, it could result in duplicate invocations of the 
function.
Function conﬁguration
1054

AWS Lambda
Developer Guide
Function scalability
• Be familiar with your upstream and downstream throughput constraints. While Lambda 
functions scale seamlessly with load, upstream and downstream dependencies may not have 
the same throughput capabilities. If you need to limit how high your function can scale, you can
conﬁgure reserved concurrency on your function.
• Build in throttle tolerance. If your synchronous function experiences throttling due to traﬃc 
exceeding Lambda's scaling rate, you can use the following strategies to improve throttle 
tolerance:
• Use  timeouts, retries, and backoﬀ with jitter. Implementing these strategies smooth out 
retried invocations, and helps ensure Lambda can scale up within seconds to minimize end-
user throttling.
• Use provisioned concurrency. Provisioned concurrency is the number of pre-initialized 
execution environments that Lambda allocates to your function. Lambda handles incoming 
requests using provisioned concurrency when available. Lambda can also scale your function 
above and beyond your provisioned concurrency setting if required. Conﬁguring provisioned 
concurrency incurs additional charges to your AWS account.
Metrics and alarms
• Use Using CloudWatch metrics with Lambda and  CloudWatch Alarms instead of creating or 
updating a metric from within your Lambda function code. It's a much more eﬃcient way to 
track the health of your Lambda functions, allowing you to catch issues early in the development 
process. For instance, you can conﬁgure an alarm based on the expected duration of your 
Lambda function invocation in order to address any bottlenecks or latencies attributable to your 
function code.
• Leverage your logging library and AWS Lambda Metrics and Dimensions to catch app errors 
(e.g. ERR, ERROR, WARNING, etc.)
• Use AWS Cost Anomaly Detection to detect unusual activity on your account. Cost Anomaly 
Detection uses machine learning to continuously monitor your cost and usage while minimizing 
false positive alerts. Cost Anomaly Detection uses data from AWS Cost Explorer, which has a 
delay of up to 24 hours. As a result, it can take up to 24 hours to detect an anomaly after usage 
occurs. To get started with Cost Anomaly Detection, you must ﬁrst  sign up for Cost Explorer. 
Then, access Cost Anomaly Detection.
Function scalability
1055

AWS Lambda
Developer Guide
Working with streams
• Test with diﬀerent batch and record sizes so that the polling frequency of each event source is 
tuned to how quickly your function is able to complete its task. The CreateEventSourceMapping
BatchSize parameter controls the maximum number of records that can be sent to your function 
with each invoke. A larger batch size can often more eﬃciently absorb the invoke overhead 
across a larger set of records, increasing your throughput.
By default, Lambda invokes your function as soon as records are available. If the batch that 
Lambda reads from the event source has only one record in it, Lambda sends only one record 
to the function. To avoid invoking the function with a small number of records, you can tell the 
event source to buﬀer records for up to 5 minutes by conﬁguring a batching window. Before 
invoking the function, Lambda continues to read records from the event source until it has 
gathered a full batch, the batching window expires, or the batch reaches the payload limit of 6 
MB. For more information, see Batching behavior.
Warning
Lambda event source mappings process each event at least once, and duplicate 
processing of records can occur. To avoid potential issues related to duplicate events, we 
strongly recommend that you make your function code idempotent. To learn more, see
How do I make my Lambda function idempotent in the AWS Knowledge Center.
• Increase Kinesis stream processing throughput by adding shards. A Kinesis stream is composed 
of one or more shards. The rate at which Lambda can read data from Kinesis scales linearly 
with the number of shards. Increasing the number of shards will directly increase the number 
of maximum concurrent Lambda function invocations and can increase your Kinesis stream 
processing throughput. For more information about the relationship between shards and 
function invocations, see the section called “ Polling and batching streams”. If you are increasing 
the number of shards in a Kinesis stream, make sure you have picked a good partition key (see
Partition Keys) for your data, so that related records end up on the same shards and your data is 
well distributed.
• Use Amazon CloudWatch on IteratorAge to determine if your Kinesis stream is being processed. 
For example, conﬁgure a CloudWatch alarm with a maximum setting to 30000 (30 seconds).
Working with streams
1056

AWS Lambda
Developer Guide
Security best practices
• Monitor your usage of AWS Lambda as it relates to security best practices by using 
AWS Security Hub. Security Hub uses security controls to evaluate resource conﬁgurations 
and security standards to help you comply with various compliance frameworks. For more 
information about using Security Hub to evaluate Lambda resources, see AWS Lambda controls
in the AWS Security Hub User Guide.
• Monitor Lambda network activity logs using Amazon GuardDuty Lambda Protection.
GuardDuty Lambda protection helps you identify potential security threats when Lambda 
functions are invoked in your AWS account. For example, if one of your functions queries an IP 
address that is associated with cryptocurrency-related activity. GuardDuty monitors the network 
activity logs that are generated when a Lambda function is invoked. To learn more, see Lambda 
protection in the Amazon GuardDuty User Guide.
Security best practices
1057