# Configuring AWS Lambda functions

AWS Lambda
Developer Guide
Conﬁguring AWS Lambda functions
Learn how to conﬁgure the core capabilities and options for your Lambda function using the 
Lambda API or console.
Memory
Learn how and when to increase function memory.
Ephemeral storage
Learn how and when to increase your function's temporary storage capacity.
Timeout
Learn how and when to increase your function's timeout value.
Environment variables
You can make your function code portable and keep secrets out of your code by storing them in 
your function's conﬁguration by using environment variables.
Outbound networking
You can use your Lambda function with AWS resources in an Amazon VPC. Connecting your 
function to a VPC lets you access resources in a private subnet such as relational databases and 
caches.
Inbound networking
You can use an interface VPC endpoint to invoke your Lambda functions without crossing the 
public internet.
File system
You can use your Lambda function to mount a Amazon EFS to a local directory. A ﬁle system 
allows your function code to access and modify shared resources safely and at high concurrency.
Aliases
You can conﬁgure your clients to invoke a speciﬁc Lambda function version by using an alias, 
instead of updating the client.
Versions
By publishing a version of your function, you can store your code and conﬁguration as a 
separate resource that cannot be changed.
181

AWS Lambda
Developer Guide
Tags
Use tags to enable attribute-based access control (ABAC), to organize your Lambda functions, 
and to ﬁlter and generate reports on your functions using the AWS Cost Explorer or AWS Billing 
and Cost Management services.
Response streaming
You can conﬁgure your Lambda function URLs to stream response payloads back to clients. 
Response streaming can beneﬁt latency sensitive applications by improving time to ﬁrst byte 
(TTFB) performance. This is because you can send partial responses back to the client as they 
become available. Additionally, you can use response streaming to build functions that return 
larger payloads.
182

AWS Lambda
Developer Guide
Deploying Lambda functions as .zip ﬁle archives
When you create a Lambda function, you package your function code into a deployment package. 
Lambda supports two types of deployment packages: container images and .zip ﬁle archives. The 
workﬂow to create a function depends on the deployment package type. To conﬁgure a function 
deﬁned as a container image, see the section called “Container images”.
You can use the Lambda console and the Lambda API to create a function deﬁned with a .zip ﬁle 
archive. You can also upload an updated .zip ﬁle to change the function code.
Note
You cannot change the deployment package type (.zip or container image) for an existing 
function. For example, you cannot convert a container image function to use a .zip ﬁle 
archive. You must create a new function.
Topics
• Creating the function
• Using the console code editor
• Updating function code
• Changing the runtime
• Changing the architecture
• Using the Lambda API
• Downloading your function code
• AWS CloudFormation
• Encrypting Lambda .zip deployment packages
Creating the function
When you create a function deﬁned with a .zip ﬁle archive, you choose a code template, the 
language version, and the execution role for the function. You add your function code after 
Lambda creates the function.
.zip ﬁle archives
183

AWS Lambda
Developer Guide
To create the function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Choose Author from scratch or Use a blueprint to create your function.
4.
Under Basic information, do the following:
a.
For Function name, enter the function name. Function names are limited to 64 characters 
in length.
b.
For Runtime, choose the language version to use for your function.
c.
(Optional) For Architecture, choose the instruction set architecture to use for your 
function. The default architecture is x86_64. When you build the deployment package for 
your function, make sure that it is compatible with this instruction set architecture.
5.
(Optional) Under Permissions, expand Change default execution role. You can create a new
Execution role or use an existing role.
6.
(Optional) Expand Advanced settings. You can choose a Code signing conﬁguration for the 
function. You can also conﬁgure an (Amazon VPC) for the function to access.
7.
Choose Create function.
Lambda creates the new function. You can now use the console to add the function code and 
conﬁgure other function parameters and features. For code deployment instructions, see the 
handler page for the runtime your function uses.
Node.js
Deploy Node.js Lambda functions with .zip ﬁle archives
Python
Working with .zip ﬁle archives for Python Lambda functions
Ruby
Deploy Ruby Lambda functions with .zip ﬁle archives
Java
Deploy Java Lambda functions with .zip or JAR ﬁle archives
Creating the function
184

AWS Lambda
Developer Guide
Go
Deploy Go Lambda functions with .zip ﬁle archives
C#
Build and deploy C# Lambda functions with .zip ﬁle archives
PowerShell
Deploy PowerShell Lambda functions with .zip ﬁle archives
Using the console code editor
The console creates a Lambda function with a single source ﬁle. For scripting languages, you can 
edit this ﬁle and add more ﬁles using the built-in code editor. To save your changes, choose Save. 
Then, to run your code, choose Test.
When you save your function code, the Lambda console creates a .zip ﬁle archive deployment 
package. When you develop your function code outside of the console (using an IDE) you need to
create a deployment package to upload your code to the Lambda function.
Updating function code
For scripting languages (Node.js, Python, and Ruby), you can edit your function code in the 
embedded code editor. If the code is larger than 3MB, or if you need to add libraries, or for 
languages that the editor doesn't support (Java, Go, C#), you must upload your function code as 
a .zip archive. If the .zip ﬁle archive is smaller than 50 MB, you can upload the .zip ﬁle archive from 
your local machine. If the ﬁle is larger than 50 MB, upload the ﬁle to the function from an Amazon 
S3 bucket.
To upload function code as a .zip archive
1.
Open the Functions page of the Lambda console.
2.
Choose the function to update and choose the Code tab.
3.
Under Code source, choose Upload from.
4.
Choose .zip ﬁle, and then choose Upload.
•
In the ﬁle chooser, select the new image version, choose Open, and then choose Save.
Using the console code editor
185

AWS Lambda
Developer Guide
5.
(Alternative to step 4) Choose Amazon S3 location.
•
In the text box, enter the S3 link URL of the .zip ﬁle archive, then choose Save.
Changing the runtime
If you update the function conﬁguration to use a new runtime, you may need to update the 
function code to be compatible with the new runtime. If you update the function conﬁguration to 
use a diﬀerent runtime, you must provide new function code that is compatible with the runtime 
and architecture. For instructions on how to create a deployment package for the function code, 
see the handler page for the runtime that the function uses.
The Node.js 20, Python 3.12, Java 21, .NET 8, Ruby 3.3, and later base images are based on the 
Amazon Linux 2023 minimal container image. Earlier base images use Amazon Linux 2. AL2023 
provides several advantages over Amazon Linux 2, including a smaller deployment footprint and 
updated versions of libraries such as glibc. For more information, see Introducing the Amazon 
Linux 2023 runtime for AWS Lambda on the AWS Compute Blog.
To change the runtime
1.
Open the Functions page of the Lambda console.
2.
Choose the function to update and choose the Code tab.
3.
Scroll down to the Runtime settings section, which is under the code editor.
4.
Choose Edit.
a.
For Runtime, select the runtime identiﬁer.
b.
For Handler, specify ﬁle name and handler for your function.
c.
For Architecture, choose the instruction set architecture to use for your function.
5.
Choose Save.
Changing the architecture
Before you can change the instruction set architecture, you need to ensure that your function's 
code is compatible with the target architecture.
If you use Node.js, Python, or Ruby and you edit your function code in the embedded editor, the 
existing code may run without modiﬁcation.
Changing the runtime
186

AWS Lambda
Developer Guide
However, if you provide your function code using a .zip ﬁle archive deployment package, you 
must prepare a new .zip ﬁle archive that is compiled and built correctly for the target runtime and 
instruction-set architecture. For instructions, see the handler page for your function runtime.
To change the instruction set architecture
1.
Open the Functions page of the Lambda console.
2.
Choose the function to update and choose the Code tab.
3.
Under Runtime settings, choose Edit.
4.
For Architecture, choose the instruction set architecture to use for your function.
5.
Choose Save.
Using the Lambda API
To create and conﬁgure a function that uses a .zip ﬁle archive, use the following API operations:
• CreateFunction
• UpdateFunctionCode
• UpdateFunctionConﬁguration
Downloading your function code
You can download the current unpublished ($LATEST) version of your function code .zip via the 
Lambda console. To do this, ﬁrst ensure that you have the following IAM permissions:
• iam:GetPolicy
• iam:GetPolicyVersion
• iam:GetRole
• iam:GetRolePolicy
• iam:ListAttachedRolePolicies
• iam:ListRolePolicies
• iam:ListRoles
Using the Lambda API
187

AWS Lambda
Developer Guide
To download the function code .zip
1.
Open the Functions page of the Lambda console.
2.
Choose the function you want to download the function code .zip for.
3.
In the Function overview, choose the Download button, then choose Download function 
code .zip.
•
Alternatively, choose Download AWS SAM ﬁle to generate and download a SAM template 
based on your function's conﬁguration. You can also choose Download both to download 
both the .zip and the SAM template.
AWS CloudFormation
You can use AWS CloudFormation to create a Lambda function that uses a .zip ﬁle archive. In your 
AWS CloudFormation template, the AWS::Lambda::Function resource speciﬁes the Lambda 
function. For descriptions of the properties in the AWS::Lambda::Function resource, see
AWS::Lambda::Function in the AWS CloudFormation User Guide.
In the AWS::Lambda::Function resource, set the following properties to create a function 
deﬁned as a .zip ﬁle archive:
• AWS::Lambda::Function
• PackageType – Set to Zip.
• Code – Enter the Amazon S3 bucket name and .zip ﬁle name in the S3Bucket and
S3Keyﬁelds. For Node.js or Python, you can provide inline source code of your Lambda 
function.
• Runtime – Set the runtime value.
• Architecture – Set the architecture value to arm64 to use the AWS Graviton2 processor. By 
default, the architecture value is x86_64.
Encrypting Lambda .zip deployment packages
Lambda always provides server-side encryption at rest for .zip deployment packages and function 
conﬁguration details with an AWS KMS key. By default, Lambda uses an AWS owned key. If this 
default behavior suits your workﬂow, you don't need to set up anything else. AWS doesn't charge 
you to use this key.
AWS CloudFormation
188

AWS Lambda
Developer Guide
If you prefer, you can provide an AWS KMS customer managed key instead. You might do this 
to have control over rotation of the KMS key or to meet the requirements of your organization 
for managing KMS keys. When you use a customer managed key, only users in your account with 
access to the KMS key can view or manage the function's code or conﬁguration.
Customer managed keys incur standard AWS KMS charges. For more information, see AWS Key 
Management Service pricing.
Create a customer managed key
You can create a symmetric customer managed key by using the AWS Management Console, or the 
AWS KMS APIs.
To create a symmetric customer managed key
Follow the steps for Creating symmetric encryption Creating symmetric KMS keys in the AWS Key 
Management Service Developer Guide.
Permissions
Key policy
Key policies control access to your customer managed key. Every customer managed key must have 
exactly one key policy, which contains statements that determine who can use the key and how 
they can use it. For more information, see How to change a key policy in the AWS Key Management 
Service Developer Guide.
When you use a customer managed key to encrypt a .zip deployment package, Lambda doesn't add 
a grant to the key. Instead, your AWS KMS key policy must allow Lambda to call the following AWS 
KMS API operations on your behalf:
• kms:GenerateDataKey
• kms:Decrypt
The following example key policy allows all Lambda functions in account 111122223333 to call 
the required AWS KMS operations for the speciﬁed customer managed key:
Encryption
189

AWS Lambda
Developer Guide
Example AWS KMS key policy
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Effect": "Allow", 
      "Principal": { 
        "Service": "lambda.amazonaws.com" 
      }, 
      "Action": [ 
         "kms:GenerateDataKey", 
        "kms:Decrypt"
      ], 
      "Resource": "", 
      "Condition": { 
        "StringLike": { 
          "kms:EncryptionContext:aws:lambda:FunctionArn": "arn:aws:lambda:us-
east-1:111122223333:function:*" 
        } 
      } 
    } 
  ]
}
For more information about troubleshooting key access, see the AWS Key Management Service 
Developer Guide.
Principal permissions
When you use a customer managed key to encrypt a .zip deployment package, only principals with 
access to that key can access the .zip deployment package. For example, principals who don't have 
access to the customer managed key can't download the .zip package using the presigned S3 URL 
that's included in the GetFunction response. An AccessDeniedException is returned in the Code
section of the response.
Example AWS KMS AccessDeniedException
{ 
Encryption
190

AWS Lambda
Developer Guide
    "Code": { 
        "RepositoryType": "S3", 
        "Error": { 
            "ErrorCode": "AccessDeniedException", 
            "Message": "KMS access is denied. Check your KMS permissions. KMS 
 Exception: AccessDeniedException KMS Message: User: arn:aws:sts::111122223333:assumed-
role/LambdaTestRole/session is not authorized to perform: kms:Decrypt on resource: 
 arn:aws:kms:us-east-1:111122223333:key/key-id with an explicit deny in a resource-
based policy" 
        }, 
        "SourceKMSKeyArn": "arn:aws:kms:us-east-1:111122223333:key/key-id" 
    }, 
 ...
For more information about permissions for AWS KMS keys, see Authentication and access control 
for AWS KMS.
Using a customer managed key for your .zip deployment package
Use the following API parameters to conﬁgure customer managed keys for .zip deployment 
packages:
• SourceKMSKeyArn: Encrypts the source .zip deployment package (the ﬁle that you upload).
• KMSKeyArn: Encrypts environment variables and Lambda SnapStart snapshots.
When SourceKMSKeyArn and KMSKeyArn are both speciﬁed, Lambda uses the KMSKeyArn key 
to encrypt the unzipped version of the package that Lambda uses to invoke the function. When
SourceKMSKeyArn is speciﬁed but KMSKeyArn is not, Lambda uses an AWS managed key to 
encrypt the unzipped version of the package.
Lambda console
To add customer managed key encryption when you create a function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Choose Author from scratch or Container image.
4.
Under Basic information, do the following:
a.
For Function name, enter the function name.
Encryption
191

AWS Lambda
Developer Guide
b.
For Runtime, choose the language version to use for your function.
5.
Expand Advanced settings, and then select Enable encryption with an AWS KMS 
customer managed key.
6.
Choose a customer managed key.
7.
Choose Create function.
To remove customer managed key encryption, or to use a diﬀerent key, you must upload 
the .zip deployment package again.
To add customer managed key encryption to an existing function
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
In the Code source pane, choose Upload from.
4.
Choose .zip ﬁle or Amazon S3 location.
5.
Upload the ﬁle or enter the Amazon S3 location.
6.
Choose Enable encryption with an AWS KMS customer managed key.
7.
Choose a customer managed key.
8.
Choose Save.
AWS CLI
To add customer managed key encryption when you create a function
In the following create-function example:
• --zip-file: Speciﬁes the local path to the .zip deployment package.
• --source-kms-key-arn: Speciﬁes the customer managed key to encrypt the zipped 
version of the deployment package.
Encryption
192

AWS Lambda
Developer Guide
• --kms-key-arn: Speciﬁes the customer managed key to encrypt the environment variables 
and the unzipped version of the deployment package.
aws lambda create-function \ 
  --function-name myFunction \ 
  --runtime nodejs22.x \ 
  --handler index.handler \ 
  --role arn:aws:iam::111122223333:role/service-role/my-lambda-role \ 
   --zip-file fileb://myFunction.zip \ 
   --source-kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key-id \ 
   --kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key2-id
In the following create-function example:
• --code: Speciﬁes the location of .zip ﬁle in an Amazon S3 bucket. You only need to use the
S3ObjectVersion parameter for versioned objects.
• --source-kms-key-arn: Speciﬁes the customer managed key to encrypt the zipped 
version of the deployment package.
• --kms-key-arn: Speciﬁes the customer managed key to encrypt the environment variables 
and the unzipped version of the deployment package.
aws lambda create-function \ 
  --function-name myFunction \ 
  --runtime nodejs22.x --handler index.handler \ 
  --role arn:aws:iam::111122223333:role/service-role/my-lambda-role \ 
   --code S3Bucket=amzn-s3-demo-
bucket,S3Key=myFileName.zip,S3ObjectVersion=myObjectVersion \ 
   --source-kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key-id \ 
   --kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key2-id         
To add customer managed key encryption to an existing function
In the following update-function-code example:
• --zip-file: Speciﬁes the local path to the .zip deployment package.
• --source-kms-key-arn: Speciﬁes the customer managed key to encrypt the zipped 
version of the deployment package. Lambda uses an AWS owned key to encrypt the unzipped 
package for function invocations. If you want to use a customer managed key to encrypt the 
Encryption
193

AWS Lambda
Developer Guide
unzipped version of the package, run the update-function-conﬁguration command with the
--kms-key-arn option.
aws lambda update-function-code \ 
  --function-name myFunction \ 
   --zip-file fileb://myFunction.zip \ 
   --source-kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key-id
In the following update-function-code example:
• --s3-bucket: Speciﬁes the location of the .zip ﬁle in an Amazon S3 bucket.
• --s3-key: Speciﬁes the Amazon S3 key of the deployment package.
• --s3-object-version: For versioned objects, the version of the deployment package 
object to use.
• --source-kms-key-arn: Speciﬁes the customer managed key to encrypt the zipped 
version of the deployment package. Lambda uses an AWS owned key to encrypt the unzipped 
package for function invocations. If you want to use a customer managed key to encrypt the 
unzipped version of the package, run the update-function-conﬁguration command with the
--kms-key-arn option.
aws lambda update-function-code \ 
  --function-name myFunction \ 
   --s3-bucket amzn-s3-demo-bucket \ 
   --s3-key myFileName.zip \ 
   --s3-object-version myObject Version
  --source-kms-key-arn arn:aws:kms:us-east-1:111122223333:key/key-id
To remove customer managed key encryption from an existing function
In the following update-function-code example, --zip-file speciﬁes the local path to the .zip 
deployment package. When you run this command without the --source-kms-key-arn
option, Lambda uses an AWS owned key to encrypt the zipped version of the deployment 
package.
aws lambda update-function-code \ 
  --function-name myFunction \ 
   --zip-file fileb://myFunction.zip
Encryption
194

AWS Lambda
Developer Guide
Encryption
195

AWS Lambda
Developer Guide
Create a Lambda function using a container image
Your AWS Lambda function's code consists of scripts or compiled programs and their dependencies. 
You use a deployment package to deploy your function code to Lambda. Lambda supports two 
types of deployment packages: container images and .zip ﬁle archives.
There are three ways to build a container image for a Lambda function:
• Using an AWS base image for Lambda
The AWS base images are preloaded with a language runtime, a runtime interface client to 
manage the interaction between Lambda and your function code, and a runtime interface 
emulator for local testing.
• Using an AWS OS-only base image
AWS OS-only base images contain an Amazon Linux distribution and the runtime interface 
emulator. These images are commonly used to create container images for compiled languages, 
such as Go and Rust, and for a language or language version that Lambda doesn't provide a base 
image for, such as Node.js 19. You can also use OS-only base images to implement a custom 
runtime. To make the image compatible with Lambda, you must include a runtime interface 
client for your language in the image.
• Using a non-AWS base image
You can use an alternative base image from another container registry, such as Alpine Linux 
or Debian. You can also use a custom image created by your organization. To make the image 
compatible with Lambda, you must include a runtime interface client for your language in the 
image.
Tip
To reduce the time it takes for Lambda container functions to become active, see Use 
multi-stage builds in the Docker documentation. To build eﬃcient container images, follow 
the Best practices for writing Dockerﬁles.
To create a Lambda function from a container image, build your image locally and upload it to 
an Amazon Elastic Container Registry (Amazon ECR) repository. If you're using a container image 
provided by an AWS Marketplace seller, you need to clone the image to your private Amazon ECR 
Container images
196

AWS Lambda
Developer Guide
repository ﬁrst. Then, specify the repository URI when you create the function. The Amazon ECR 
repository must be in the same AWS Region as the Lambda function. You can create a function 
using an image in a diﬀerent AWS account, as long as the image is in the same Region as the 
Lambda function. For more information, see  Amazon ECR cross-account permissions.
Note
Lambda does not support Amazon ECR FIPS endpoints for container images. If 
your repository URI includes ecr-fips, you are using a FIPS endpoint. Example:
111122223333.dkr.ecr-fips.us-east-1.amazonaws.com.
This page explains the base image types and requirements for creating Lambda-compatible 
container images.
Note
You cannot change the deployment package type (.zip or container image) for an existing 
function. For example, you cannot convert a container image function to use a .zip ﬁle 
archive. You must create a new function.
Topics
• Requirements
• Using an AWS base image for Lambda
• Using an AWS OS-only base image
• Using a non-AWS base image
• Runtime interface clients
• Amazon ECR permissions
• Function lifecycle
Requirements
Install the AWS CLI version 2 and the Docker CLI. Additionally, note the following requirements:
Requirements
197

AWS Lambda
Developer Guide
• The container image must implement the Using the Lambda runtime API for custom runtimes. 
The AWS open-source runtime interface clients implement the API. You can add a runtime 
interface client to your preferred base image to make it compatible with Lambda.
• The container image must be able to run on a read-only ﬁle system. Your function code can 
access a writable /tmp directory with between 512 MB and 10,240 MB, in 1-MB increments, of 
storage.
• The default Lambda user must be able to read all the ﬁles required to run your function code. 
Lambda follows security best practices by deﬁning a default Linux user with least-privileged 
permissions. This means that you don't need to specify a USER in your Dockerﬁle. Verify that 
your application code does not rely on ﬁles that other Linux users are restricted from running.
• Lambda supports only Linux-based container images.
• Lambda provides multi-architecture base images. However, the image you build for your function 
must target only one of the architectures. Lambda does not support functions that use multi-
architecture container images.
Using an AWS base image for Lambda
You can use one of the AWS base images for Lambda to build the container image for your 
function code. The base images are preloaded with a language runtime and other components 
required to run a container image on Lambda. You add your function code and dependencies to the 
base image and then package it as a container image.
AWS periodically provides updates to the AWS base images for Lambda. If your Dockerﬁle includes 
the image name in the FROM property, your Docker client pulls the latest version of the image 
from the Amazon ECR repository. To use the updated base image, you must rebuild your container 
image and update the function code.
The Node.js 20, Python 3.12, Java 21, .NET 8, Ruby 3.3, and later base images are based on the
Amazon Linux 2023 minimal container image. Earlier base images use Amazon Linux 2. AL2023 
provides several advantages over Amazon Linux 2, including a smaller deployment footprint and 
updated versions of libraries such as glibc.
AL2023-based images use microdnf (symlinked as dnf) as the package manager instead 
of yum, which is the default package manager in Amazon Linux 2. microdnf is a standalone 
implementation of dnf. For a list of packages that are included in AL2023-based images, refer to 
the Minimal Container columns in Comparing packages installed on Amazon Linux 2023 Container 
Using an AWS base image
198

AWS Lambda
Developer Guide
Images. For more information about the diﬀerences between AL2023 and Amazon Linux 2, see
Introducing the Amazon Linux 2023 runtime for AWS Lambda on the AWS Compute Blog.
Note
To run AL2023-based images locally, including with AWS Serverless Application Model 
(AWS SAM), you must use Docker version 20.10.10 or later.
To build a container image using an AWS base image, choose the instructions for your preferred 
language:
• Node.js
• TypeScript (uses a Node.js base image)
• Python
• Java
• Go
• .NET
• Ruby
Using an AWS OS-only base image
AWS OS-only base images contain an Amazon Linux distribution and the runtime interface 
emulator. These images are commonly used to create container images for compiled languages, 
such as Go and Rust, and for a language or language version that Lambda doesn't provide a base 
image for, such as Node.js 19. You can also use OS-only base images to implement a custom 
runtime. To make the image compatible with Lambda, you must include a runtime interface client
for your language in the image.
Tags
Runtime
Operating 
system
Dockerﬁle
Deprecation
al2023
OS-only 
Runtime
Amazon 
Linux 2023
Dockerﬁle for OS-only 
Runtime on GitHub
Jun 30, 2029
Using an AWS OS-only base image
199

AWS Lambda
Developer Guide
Tags
Runtime
Operating 
system
Dockerﬁle
Deprecation
al2
OS-only 
Runtime
Amazon 
Linux 2
Dockerﬁle for OS-only 
Runtime on GitHub
Jun 30, 2026
Amazon Elastic Container Registry Public Gallery: gallery.ecr.aws/lambda/provided
Using a non-AWS base image
Lambda supports any image that conforms to one of the following image manifest formats:
• Docker image manifest V2, schema 2 (used with Docker version 1.10 and newer)
• Open Container Initiative (OCI) Speciﬁcations (v1.0.0 and up)
Lambda supports a maximum uncompressed image size of 10 GB, including all layers.
Note
To make the image compatible with Lambda, you must include a runtime interface client
for your language in the image.
Runtime interface clients
If you use an OS-only base image or an alternative base image, you must include a runtime 
interface client in your image. The runtime interface client must extend the Using the Lambda 
runtime API for custom runtimes, which manages the interaction between Lambda and your 
function code. AWS provides open-source runtime interface clients for the following languages:
• Node.js
• Python
• Java
• .NET
• Go
• Ruby
Using a non-AWS base image
200

AWS Lambda
Developer Guide
• Rust – The Rust runtime client is an experimental package. It is subject to change and intended 
only for evaluation purposes.
If you're using a language that doesn't have an AWS-provided runtime interface client, you must 
create your own.
Amazon ECR permissions
Before you create a Lambda function from a container image, you must build the image locally and 
upload it to an Amazon ECR repository. When you create the function, specify the Amazon ECR 
repository URI.
Make sure that the permissions for the user or role that creates the function includes
GetRepositoryPolicy and SetRepositoryPolicy.
For example, use the IAM console to create a role with the following policy:
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "VisualEditor0", 
      "Effect": "Allow", 
      "Action": [ 
        "ecr:SetRepositoryPolicy", 
        "ecr:GetRepositoryPolicy" 
      ], 
      "Resource": "arn:aws:ecr:us-east-1:111122223333:repository/hello-world" 
    } 
  ]
}
Amazon ECR repository policies
For a function in the same account as the container image in Amazon ECR, you can add
ecr:BatchGetImage and ecr:GetDownloadUrlForLayer permissions to your Amazon ECR 
repository policy. The following example shows the minimum policy:
Amazon ECR permissions
201

AWS Lambda
Developer Guide
{ 
        "Sid": "LambdaECRImageRetrievalPolicy", 
        "Effect": "Allow", 
        "Principal": { 
          "Service": "lambda.amazonaws.com" 
        }, 
        "Action": [ 
          "ecr:BatchGetImage", 
          "ecr:GetDownloadUrlForLayer" 
        ] 
    }    
For more information about Amazon ECR repository permissions, see Private repository policies in 
the Amazon Elastic Container Registry User Guide.
If the Amazon ECR repository does not include these permissions, Lambda attempts to add 
them automatically. Lambda can add permissions only if the principal calling Lambda has
ecr:getRepositoryPolicy and ecr:setRepositoryPolicy permissions.
To view or edit your Amazon ECR repository permissions, follow the directions in Setting a private 
repository policy statement in the Amazon Elastic Container Registry User Guide.
Amazon ECR cross-account permissions
A diﬀerent account in the same region can create a function that uses a container image owned by 
your account. In the following example, your Amazon ECR repository permissions policy needs the 
following statements to grant access to account number 123456789012.
• CrossAccountPermission – Allows account 123456789012 to create and update Lambda 
functions that use images from this ECR repository.
• LambdaECRImageCrossAccountRetrievalPolicy – Lambda will eventually set a function's state 
to inactive if it is not invoked for an extended period. This statement is required so that Lambda 
can retrieve the container image for optimization and caching on behalf of the function owned 
by 123456789012.
Amazon ECR permissions
202

AWS Lambda
Developer Guide
Example — Add cross-account permission to your repository
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "CrossAccountPermission", 
      "Effect": "Allow", 
      "Action": [ 
        "ecr:BatchGetImage", 
        "ecr:GetDownloadUrlForLayer" 
      ], 
      "Principal": { 
        "AWS": "arn:aws:iam::123456789012:root" 
      } 
    }, 
    { 
      "Sid": "LambdaECRImageCrossAccountRetrievalPolicy", 
      "Effect": "Allow", 
      "Action": [ 
        "ecr:BatchGetImage", 
        "ecr:GetDownloadUrlForLayer" 
      ], 
      "Principal": { 
        "Service": "lambda.amazonaws.com" 
      }, 
      "Condition": { 
        "StringLike": { 
          "aws:sourceARN": "arn:aws:lambda:us-east-1:123456789012:function:*" 
        } 
      } 
    } 
  ]
}
To give access to multiple accounts, you add the account IDs to the Principal list in 
the CrossAccountPermission policy and to the Condition evaluation list in the
LambdaECRImageCrossAccountRetrievalPolicy.
Amazon ECR permissions
203

AWS Lambda
Developer Guide
If you are working with multiple accounts in an AWS Organization, we recommend that you 
enumerate each account ID in the ECR permissions policy. This approach aligns with the AWS 
security best practice of setting narrow permissions in IAM policies.
In addition to Lambda permissions, the user or role that creates the function must also have
BatchGetImage and GetDownloadUrlForLayer permissions.
Function lifecycle
After you upload a new or updated container image, Lambda optimizes the image before the 
function can process invocations. The optimization process can take a few seconds. The function 
remains in the Pending state until the process completes, when the state transitions to Active. 
You can't invoke the function until it reaches the Active state.
If a function is not invoked for multiple weeks, Lambda reclaims its optimized version, and the 
function transitions to the Inactive state. To reactivate the function, you must invoke it. Lambda 
rejects the ﬁrst invocation and the function enters the Pending state until Lambda re-optimizes 
the image. The function then returns to the Active state.
Lambda periodically fetches the associated container image from the Amazon ECR repository. If 
the corresponding container image no longer exists on Amazon ECR or permissions are revoked, 
the function enters the Failed state, and Lambda returns a failure for any function invocations.
You can use the Lambda API to get information about a function's state. For more information, see
Lambda function states.
Function lifecycle
204

AWS Lambda
Developer Guide
Conﬁgure Lambda function memory
Lambda allocates CPU power in proportion to the amount of memory conﬁgured. Memory is the 
amount of memory available to your Lambda function at runtime. You can increase or decrease the 
memory and CPU power allocated to your function using the Memory setting. You can conﬁgure 
memory between 128 MB and 10,240 MB in 1-MB increments. At 1,769 MB, a function has the 
equivalent of one vCPU (one vCPU-second of credits per second).
This page describes how and when to update the memory setting for a Lambda function.
Sections
• Determining the appropriate memory setting for a Lambda function
• Conﬁguring function memory (console)
• Conﬁguring function memory (AWS CLI)
• Conﬁguring function memory (AWS SAM)
• Accepting function memory recommendations (console)
Determining the appropriate memory setting for a Lambda function
Memory is the principal lever for controlling the performance of a function. The default setting, 
128 MB, is the lowest possible setting. We recommend that you only use 128 MB for simple 
Lambda functions, such as those that transform and route events to other AWS services. A higher 
memory allocation can improve performance for functions that use imported libraries, Lambda 
layers, Amazon Simple Storage Service (Amazon S3) or Amazon Elastic File System (Amazon 
EFS). Adding more memory proportionally increases the amount of CPU, increasing the overall 
computational power available. If a function is CPU, network or memory-bound, then increasing 
the memory setting can dramatically improve its performance.
To ﬁnd the right memory conﬁguration, monitor your functions with Amazon CloudWatch and set 
alarms if memory consumption is approaching the conﬁgured maximums. This can help identify 
memory-bound functions. For CPU-bound and IO-bound functions, monitoring the duration 
can also provide insight. In these cases, increasing the memory can help resolve the compute or 
network bottlenecks.
You can also consider using the open source AWS Lambda Power Tuning tool. This tool uses 
AWS Step Functions to run multiple concurrent versions of a Lambda function at diﬀerent 
Memory
205

AWS Lambda
Developer Guide
memory allocations and measure the performance. The input function runs in your AWS account, 
performing live HTTP calls and SDK interaction, to measure likely performance in a live production 
scenario. You can also implement a CI/CD process to use this tool to automatically measure the 
performance of new functions that you deploy.
Conﬁguring function memory (console)
You can conﬁgure the memory of your function in the Lambda console.
To update the memory of a function
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab and then choose General conﬁguration.
4.
Under General conﬁguration, choose Edit.
5.
For Memory, set a value from 128 MB to 10,240 MB.
6.
Choose Save.
Conﬁguring function memory (AWS CLI)
You can use the update-function-conﬁguration command to conﬁgure the memory of your 
function.
Example
aws lambda update-function-configuration \ 
  --function-name my-function \ 
  --memory-size 1024
Using the console
206

AWS Lambda
Developer Guide
Conﬁguring function memory (AWS SAM)
You can use the AWS Serverless Application Model to conﬁgure memory for your function. Update 
the MemorySize property in your template.yaml ﬁle and then run sam deploy.
Example template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: An AWS Serverless Application Model template describing your function.
Resources: 
   my-function: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: . 
      Description: '' 
      MemorySize: 1024
      # Other function properties...
Accepting function memory recommendations (console)
If you have administrator permissions in AWS Identity and Access Management (IAM), you can opt 
in to receive Lambda function memory setting recommendations from AWS Compute Optimizer. 
For instructions on opting in to memory recommendations for your account or organization, see
Opting in your account in the AWS Compute Optimizer User Guide.
Note
Compute Optimizer supports only functions that use x86_64 architecture.
When you've opted in and your Lambda function meets Compute Optimizer requirements, you 
can view and accept function memory recommendations from Compute Optimizer in the Lambda 
console in General conﬁguration.
Using AWS SAM
207

AWS Lambda
Developer Guide
Conﬁgure ephemeral storage for Lambda functions
Lambda provides ephemeral storage for functions in the /tmp directory. This storage is temporary 
and unique to each execution environment. You can control the amount of ephemeral storage 
allocated to your function using the Ephemeral storage setting. You can conﬁgure ephemeral 
storage between 512 MB and 10,240 MB, in 1-MB increments. All data stored in /tmp is encrypted 
at rest with a key managed by AWS.
This page describes common use cases and how to update the ephemeral storage for a Lambda 
function.
Sections
• Common use cases for increased ephemeral storage
• Conﬁguring ephemeral storage (console)
• Conﬁguring ephemeral storage (AWS CLI)
• Conﬁguring ephemeral storage (AWS SAM)
Common use cases for increased ephemeral storage
Here are several common use cases that beneﬁt from increased ephemeral storage:
• Extract-transform-load (ETL) jobs: Increase ephemeral storage when your code performs 
intermediate computation or downloads other resources to complete processing. More 
temporary space enables more complex ETL jobs to run in Lambda functions.
• Machine learning (ML) inference: Many inference tasks rely on large reference data ﬁles, 
including libraries and models. With more ephemeral storage, you can download larger models 
from Amazon Simple Storage Service (Amazon S3) to /tmp and use them in your processing.
• Data processing: For workloads that download objects from Amazon S3 in response to S3 
events, more /tmp space makes it possible to handle larger objects without using in-memory 
processing. Workloads that create PDFs or process media also beneﬁt from more ephemeral 
storage.
• Graphics processing: Image processing is a common use case for Lambda-based applications. 
For workloads that process large TIFF ﬁles or satellite images, more ephemeral storage makes it 
easier to use libraries and perform the computation in Lambda.
Ephemeral storage
208

AWS Lambda
Developer Guide
Conﬁguring ephemeral storage (console)
You can conﬁgure ephemeral storage in the Lambda console.
To modify ephemeral storage for a function
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab and then choose General conﬁguration.
4.
Under General conﬁguration, choose Edit.
5.
For Ephemeral storage, set a value between 512 MB and 10,240 MB, in 1-MB increments.
6.
Choose Save.
Conﬁguring ephemeral storage (AWS CLI)
You can use the update-function-conﬁguration command to conﬁgure ephemeral storage.
Example
aws lambda update-function-configuration \ 
  --function-name my-function \ 
  --ephemeral-storage '{"Size": 1024}'
Conﬁguring ephemeral storage (AWS SAM)
You can use the AWS Serverless Application Model to conﬁgure ephemeral storage for your 
function. Update the EphemeralStorage property in your template.yaml ﬁle and then run sam 
deploy.
Using the console
209

AWS Lambda
Developer Guide
Example template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: An AWS Serverless Application Model template describing your function.
Resources: 
   my-function: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: . 
      Description: '' 
      MemorySize: 128 
      Timeout: 120 
      Handler: index.handler 
      Runtime: nodejs22.x 
      Architectures: 
        - x86_64 
      EphemeralStorage: 
        Size: 10240
      # Other function properties...
Using AWS SAM
210

AWS Lambda
Developer Guide
Selecting and conﬁguring an instruction set architecture for 
your Lambda function
The instruction set architecture of a Lambda function determines the type of computer processor 
that Lambda uses to run the function. Lambda provides a choice of instruction set architectures:
• arm64 – 64-bit ARM architecture, for the AWS Graviton2 processor.
• x86_64 – 64-bit x86 architecture, for x86-based processors.
Note
The arm64 architecture is available in most AWS Regions. For more information, see AWS 
Lambda Pricing. In the memory prices table, choose the Arm Price tab, and then open the
Region dropdown list to see which AWS Regions support arm64 with Lambda.
For an example of how to create a function with arm64 architecture, see AWS Lambda 
Functions Powered by AWS Graviton2 Processor.
Topics
• Advantages of using arm64 architecture
• Requirements for migration to arm64 architecture
• Function code compatibility with arm64 architecture
• How to migrate to arm64 architecture
• Conﬁguring the instruction set architecture
Advantages of using arm64 architecture
Lambda functions that use arm64 architecture (AWS Graviton2 processor) can achieve signiﬁcantly 
better price and performance than the equivalent function running on x86_64 architecture. 
Consider using arm64 for compute-intensive applications such as high-performance computing, 
video encoding, and simulation workloads.
The Graviton2 CPU uses the Neoverse N1 core and supports Armv8.2 (including CRC and crypto 
extensions) plus several other architectural extensions.
Instruction sets (ARM/x86)
211

AWS Lambda
Developer Guide
Graviton2 reduces memory read time by providing a larger L2 cache per vCPU, which improves the 
latency performance of web and mobile backends, microservices, and data processing systems. 
Graviton2 also provides improved encryption performance and supports instruction sets that 
improve the latency of CPU-based machine learning inference.
For more information about AWS Graviton2, see AWS Graviton Processor.
Requirements for migration to arm64 architecture
When you select a Lambda function to migrate to arm64 architecture, to ensure a smooth 
migration, make sure that your function meets the following requirements:
• The deployment package contains only open-source components and source code that you 
control, so that you can make any necessary updates for the migration.
• If the function code includes third-party dependencies, each library or package provides an 
arm64 version.
Function code compatibility with arm64 architecture
Your Lambda function code must be compatible with the instruction set architecture of the 
function. Before you migrate a function to arm64 architecture, note the following points about the 
current function code:
• If you added your function code using the embedded code editor, your code probably runs on 
either architecture without modiﬁcation.
• If you uploaded your function code, you must upload new code that is compatible with your 
target architecture.
• If your function uses layers, you must check each layer to ensure that it is compatible with the 
new architecture. If a layer is not compatible, edit the function to replace the current layer 
version with a compatible layer version.
• If your function uses Lambda extensions, you must check each extension to ensure that it is 
compatible with the new architecture.
• If your function uses a container image deployment package type, you must create a new 
container image that is compatible with the architecture of the function.
How to migrate to arm64 architecture
Requirements for migration to arm64 architecture
212

AWS Lambda
Developer Guide
To migrate a Lambda function to the arm64 architecture, we recommend following these steps:
1. Build the list of dependencies for your application or workload. Common dependencies include:
• All the libraries and packages that the function uses.
• The tools that you use to build, deploy, and test the function, such as compilers, test suites, 
continuous integration and continuous delivery (CI/CD) pipelines, provisioning tools, and 
scripts.
• The Lambda extensions and third-party tools that you use to monitor the function in 
production.
2. For each of the dependencies, check the version, and then check whether arm64 versions are 
available.
3. Build an environment to migrate your application.
4. Bootstrap the application.
5. Test and debug the application.
6. Test the performance of the arm64 function. Compare the performance with the x86_64 
version.
7. Update your infrastructure pipeline to support arm64 Lambda functions.
8. Stage your deployment to production.
For example, use alias routing conﬁguration to split traﬃc between the x86 and arm64 versions 
of the function, and compare the performance and latency.
For more information about how to create a code environment for arm64 architecture, including 
language-speciﬁc information for Java, Go, .NET, and Python, see the Getting started with AWS 
Graviton GitHub repository.
Conﬁguring the instruction set architecture
You can conﬁgure the instruction set architecture for new and existing Lambda functions using 
the Lambda console, AWS SDKs, AWS Command Line Interface (AWS CLI), or AWS CloudFormation. 
Follow these steps to change the instruction set architecture for an existing Lambda function from 
the console.
1.
Open the Functions page of the Lambda console.
2.
Choose the name of the function that you want to conﬁgure the instruction set architecture 
for.
Conﬁguring the instruction set architecture
213

AWS Lambda
Developer Guide
3.
On the main Code tab, for the Runtime settings section, choose Edit.
4.
Under Architecture, choose the instruction set architecture you want your function to use.
5.
Choose Save.
Conﬁguring the instruction set architecture
214

AWS Lambda
Developer Guide
Conﬁgure Lambda function timeout
Lambda runs your code for a set amount of time before timing out. Timeout is the maximum 
amount of time in seconds that a Lambda function can run. The default value for this setting is 3 
seconds, but you can adjust this in increments of 1 second up to a maximum value of 900 seconds 
(15 minutes).
This page describes how and when to update the timeout setting for a Lambda function.
Sections
• Determining the appropriate timeout value for a Lambda function
• Conﬁguring timeout (console)
• Conﬁguring timeout (AWS CLI)
• Conﬁguring timeout (AWS SAM)
Determining the appropriate timeout value for a Lambda function
If the timeout value is close to the average duration of a function, there is a higher risk that the 
function will time out unexpectedly. The duration of a function can vary based on the amount of 
data transfer and processing, and the latency of any services the function interacts with. Some 
common causes of timeout include:
• Downloads from Amazon Simple Storage Service (Amazon S3) are larger or take longer than 
average.
• A function makes a request to another service, which takes longer to respond.
• The parameters provided to a function require more computational complexity in the function, 
which causes the invocation to take longer.
When testing your application, ensure that your tests accurately reﬂect the size and quantity of 
data and realistic parameter values. Tests often use small samples for convenience, but you should 
use datasets at the upper bounds of what is reasonably expected for your workload.
Conﬁguring timeout (console)
You can conﬁgure function timeout in the Lambda console.
Timeout
215

AWS Lambda
Developer Guide
To modify the timeout for a function
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab and then choose General conﬁguration.
4.
Under General conﬁguration, choose Edit.
5.
For Timeout, set a value between 1 and 900 seconds (15 minutes).
6.
Choose Save.
Conﬁguring timeout (AWS CLI)
You can use the update-function-conﬁguration command to conﬁgure the timeout value, in 
seconds. The following example command increases the function timeout to 120 seconds (2 
minutes).
Example
aws lambda update-function-configuration \ 
  --function-name my-function \ 
  --timeout 120
Conﬁguring timeout (AWS SAM)
You can use the AWS Serverless Application Model to conﬁgure the timeout value for your 
function. Update the Timeout property in your template.yaml ﬁle and then run sam deploy.
Example template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Using the AWS CLI
216

AWS Lambda
Developer Guide
Description: An AWS Serverless Application Model template describing your function.
Resources: 
   my-function: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: . 
      Description: '' 
      MemorySize: 128 
      Timeout: 120
      # Other function properties...
Using AWS SAM
217

AWS Lambda
Developer Guide
Working with Lambda environment variables
You can use environment variables to adjust your function's behavior without updating code. An 
environment variable is a pair of strings that is stored in a function's version-speciﬁc conﬁguration. 
The Lambda runtime makes environment variables available to your code and sets additional 
environment variables that contain information about the function and invocation request.
Note
To increase security, we recommend that you use AWS Secrets Manager instead of 
environment variables to store database credentials and other sensitive information like 
API keys or authorization tokens. For more information, see Use Secrets Manager secrets in 
Lambda functions.
Environment variables are not evaluated before the function invocation. Any value you deﬁne is 
considered a literal string and not expanded. Perform the variable evaluation in your function code.
Creating Lambda environment variables
You can conﬁgure environment variables in Lambda using the Lambda console, the AWS Command 
Line Interface (AWS CLI), AWS Serverless Application Model (AWS SAM), or using an AWS SDK.
Console
You deﬁne environment variables on the unpublished version of your function. When you 
publish a version, the environment variables are locked for that version along with other
version-speciﬁc conﬁguration settings.
You create an environment variable for your function by deﬁning a key and a value. Your 
function uses the name of the key to retrieve the value of the environment variable.
To set environment variables in the Lambda console
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab, then choose Environment variables.
4.
Under Environment variables, choose Edit.
5.
Choose Add environment variable.
Environment variables
218

AWS Lambda
Developer Guide
6.
Enter a key and value.
Requirements
• Keys start with a letter and are at least two characters.
• Keys only contain letters, numbers, and the underscore character (_).
• Keys aren't reserved by Lambda.
• The total size of all environment variables doesn't exceed 4 KB.
7.
Choose Save.
To generate a list of environment variables in the console code editor
You can generate a list of environment variables in the Lambda code editor. This is a quick way 
to reference your environment variables while you code.
1.
Choose the Code tab.
2.
Scroll down to the ENVIRONMENT VARIABLES section of the code editor. Existing 
environment variables are listed here:
3.
To create new environment variables, choose the choose the plus sign 
(
):
Environment variables remain encrypted when listed in the console code editor. If you enabled 
encryption helpers for encryption in transit, then those settings remain unchanged. For more 
information, see Securing Lambda environment variables.
The environment variables list is read-only and is available only on the Lambda console. This 
ﬁle is not included when you download the function's .zip ﬁle archive, and you can't add 
environment variables by uploading this ﬁle.
Create environment variables
219

AWS Lambda
Developer Guide
AWS CLI
The following example sets two environment variables on a function named my-function.
aws lambda update-function-configuration \ 
  --function-name my-function \ 
  --environment "Variables={BUCKET=amzn-s3-demo-bucket,KEY=file.txt}"
When you apply environment variables with the update-function-configuration
command, the entire contents of the Variables structure is replaced. To retain existing 
environment variables when you add a new one, include all existing values in your request.
To get the current conﬁguration, use the get-function-configuration command.
aws lambda get-function-configuration \ 
  --function-name my-function
You should see the following output:
{ 
    "FunctionName": "my-function", 
    "FunctionArn": "arn:aws:lambda:us-east-2:111122223333:function:my-function", 
    "Runtime": "nodejs22.x", 
    "Role": "arn:aws:iam::111122223333:role/lambda-role", 
    "Environment": { 
        "Variables": { 
            "BUCKET": "amzn-s3-demo-bucket", 
            "KEY": "file.txt" 
        } 
    }, 
    "RevisionId": "0894d3c1-2a3d-4d48-bf7f-abade99f3c15", 
    ...
}
You can pass the revision ID from the output of get-function-configuration as a 
parameter to update-function-configuration. This ensures that the values don't change 
between when you read the conﬁguration and when you update it.
To conﬁgure a function's encryption key, set the KMSKeyARN option.
aws lambda update-function-configuration \ 
Create environment variables
220

AWS Lambda
Developer Guide
  --function-name my-function \ 
  --kms-key-arn arn:aws:kms:us-east-2:111122223333:key/055efbb4-xmpl-4336-
ba9c-538c7d31f599
AWS SAM
You can use the AWS Serverless Application Model to conﬁgure environment variables for your 
function. Update the Environment and Variables properties in your template.yaml ﬁle and 
then run sam deploy.
Example template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: An AWS Serverless Application Model template describing your function.
Resources: 
   my-function: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: . 
      Description: '' 
      MemorySize: 128 
      Timeout: 120 
      Handler: index.handler 
      Runtime: nodejs22.x 
      Architectures: 
        - x86_64 
      EphemeralStorage: 
        Size: 10240 
      Environment: 
        Variables: 
           BUCKET: amzn-s3-demo-bucket
          KEY: file.txt
      # Other function properties...
AWS SDKs
To manage environment variables using an AWS SDK, use the following API operations.
• UpdateFunctionConﬁguration
• GetFunctionConﬁguration
• CreateFunction
Create environment variables
221

AWS Lambda
Developer Guide
To learn more, refer to the AWS SDK documentation for your preferred programming language.
Example scenario for environment variables
You can use environment variables to customize function behavior in your test environment and 
production environment. For example, you can create two functions with the same code but 
diﬀerent conﬁgurations. One function connects to a test database, and the other connects to a 
production database. In this situation, you use environment variables to pass the hostname and 
other connection details for the database to the function.
The following example shows how to deﬁne the database host and database name as environment 
variables.
If you want your test environment to generate more debug information than the production 
environment, you could set an environment variable to conﬁgure your test environment to use 
more verbose logging or more detailed tracing.
For example, in your test environment, you could set an environment variable with the key
LOG_LEVEL and a value indicating a log level of debug or trace. In your Lambda function's code, 
you can then use this environment variable to set the log level.
The following code examples in Python and Node.js illustrate how you can achieve this. These 
examples assume your environment variable has a value of DEBUG in Python or debug in Node.js.
Python
Example Python code to set log level
import os
import logging
Example scenario for environment variables
222

AWS Lambda
Developer Guide
# Initialize the logger
logger = logging.getLogger()
# Get the log level from the environment variable and default to INFO if not set
log_level = os.environ.get('LOG_LEVEL', 'INFO')
# Set the log level
logger.setLevel(log_level)
def lambda_handler(event, context): 
    # Produce some example log outputs 
    logger.debug('This is a log with detailed debug information - shown only in test 
 environment') 
    logger.info('This is a log with standard information - shown in production and 
 test environments') 
     
Node.js (ES module format)
Example Node.js code to set log level
This example uses the winston logging library. Use npm to add this library to your function's 
deployment package. For more information, see the section called “Creating a .zip deployment 
package with dependencies”.
import winston from 'winston';
// Initialize the logger using the log level from environment variables, defaulting 
 to INFO if not set
const logger = winston.createLogger({ 
   level: process.env.LOG_LEVEL || 'info', 
   format: winston.format.json(), 
   transports: [new winston.transports.Console()]
});
export const handler = async (event) => { 
   // Produce some example log outputs 
   logger.debug('This is a log with detailed debug information - shown only in test 
 environment'); 
   logger.info('This is a log with standard information - shown in production and 
 test environment'); 
    
};
Example scenario for environment variables
223

AWS Lambda
Developer Guide
Retrieving Lambda environment variables
To retrieve environment variables in your function code, use the standard method for your 
programming language.
Node.js
let region = process.env.AWS_REGION
Python
import os 
  region = os.environ['AWS_REGION']
Note
In some cases, you may need to use the following format:
region = os.environ.get('AWS_REGION')
Ruby
region = ENV["AWS_REGION"]
Java
String region = System.getenv("AWS_REGION");
Go
var region = os.Getenv("AWS_REGION")
C#
string region = Environment.GetEnvironmentVariable("AWS_REGION");
Retrieve environment variables
224

AWS Lambda
Developer Guide
PowerShell
$region = $env:AWS_REGION
Lambda stores environment variables securely by encrypting them at rest. You can conﬁgure 
Lambda to use a diﬀerent encryption key, encrypt environment variable values on the client side, 
or set environment variables in an AWS CloudFormation template with AWS Secrets Manager.
Deﬁned runtime environment variables
Lambda runtimes set several environment variables during initialization. Most of the environment 
variables provide information about the function or runtime. The keys for these environment 
variables are reserved and cannot be set in your function conﬁguration.
Reserved environment variables
• _HANDLER – The handler location conﬁgured on the function.
• _X_AMZN_TRACE_ID – The X-Ray tracing header. This environment variable changes with each 
invocation.
• This environment variable is not deﬁned for OS-only runtimes (the provided runtime family). 
You can set _X_AMZN_TRACE_ID for custom runtimes using the Lambda-Runtime-Trace-Id
response header from the Next invocation.
• For Java runtime versions 17 and later, this environment variable is not used. Instead, Lambda 
stores tracing information in the com.amazonaws.xray.traceHeader system property.
• AWS_DEFAULT_REGION – The default AWS Region where the Lambda function is executed.
• AWS_REGION – The AWS Region where the Lambda function is executed. If deﬁned, this value 
overrides the AWS_DEFAULT_REGION.
• For more information about using the AWS Region environment variables with AWS SDKs, see
AWS Region in the AWS SDKs and Tools Reference Guide.
• AWS_EXECUTION_ENV – The runtime identiﬁer, preﬁxed by AWS_Lambda_ (for example,
AWS_Lambda_java8). This environment variable is not deﬁned for OS-only runtimes (the
provided runtime family).
• AWS_LAMBDA_FUNCTION_NAME – The name of the function.
• AWS_LAMBDA_FUNCTION_MEMORY_SIZE – The amount of memory available to the function in 
MB.
Deﬁned runtime environment variables
225

AWS Lambda
Developer Guide
• AWS_LAMBDA_FUNCTION_VERSION – The version of the function being executed.
• AWS_LAMBDA_INITIALIZATION_TYPE – The initialization type of the function, which is on-
demand, provisioned-concurrency, or snap-start. For information, see  Conﬁguring 
provisioned concurrency or Improving startup performance with Lambda SnapStart.
• AWS_LAMBDA_LOG_GROUP_NAME, AWS_LAMBDA_LOG_STREAM_NAME – The name of the Amazon 
CloudWatch Logs group and stream for the function. The AWS_LAMBDA_LOG_GROUP_NAME and
AWS_LAMBDA_LOG_STREAM_NAME environment variables are not available in Lambda SnapStart 
functions.
• AWS_ACCESS_KEY, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN – 
The access keys obtained from the function's execution role.
• AWS_LAMBDA_RUNTIME_API – (Custom runtime) The host and port of the runtime API.
• LAMBDA_TASK_ROOT – The path to your Lambda function code.
• LAMBDA_RUNTIME_DIR – The path to runtime libraries.
The following additional environment variables aren't reserved and can be extended in your 
function conﬁguration.
Unreserved environment variables
• LANG – The locale of the runtime (en_US.UTF-8).
• PATH – The execution path (/usr/local/bin:/usr/bin/:/bin:/opt/bin).
• LD_LIBRARY_PATH – The system library path (/var/lang/lib:/lib64:/usr/lib64:
$LAMBDA_RUNTIME_DIR:$LAMBDA_RUNTIME_DIR/lib:$LAMBDA_TASK_ROOT:
$LAMBDA_TASK_ROOT/lib:/opt/lib).
• NODE_PATH – (Node.js) The Node.js library path (/opt/nodejs/node12/node_modules/:/
opt/nodejs/node_modules:$LAMBDA_RUNTIME_DIR/node_modules).
• PYTHONPATH – (Python) The Python library path ($LAMBDA_RUNTIME_DIR).
• GEM_PATH – (Ruby) The Ruby library path ($LAMBDA_TASK_ROOT/vendor/bundle/
ruby/3.3.0:/opt/ruby/gems/3.3.0).
• AWS_XRAY_CONTEXT_MISSING – For X-Ray tracing, Lambda sets this to LOG_ERROR to avoid 
throwing runtime errors from the X-Ray SDK.
• AWS_XRAY_DAEMON_ADDRESS – For X-Ray tracing, the IP address and port of the X-Ray daemon.
Deﬁned runtime environment variables
226

AWS Lambda
Developer Guide
• AWS_LAMBDA_DOTNET_PREJIT – (.NET) Set this variable to enable or disable .NET speciﬁc 
runtime optimizations. Values include always, never, and provisioned-concurrency. For 
more information, see Conﬁguring provisioned concurrency for a function.
• TZ – The environment's time zone (:UTC). The execution environment uses NTP to synchronize 
the system clock.
The sample values shown reﬂect the latest runtimes. The presence of speciﬁc variables or their 
values can vary on earlier runtimes.
Securing Lambda environment variables
For securing your environment variables, you can use server-side encryption to protect your data at 
rest and client-side encryption to protect your data in transit.
Note
To increase database security, we recommend that you use AWS Secrets Manager instead of 
environment variables to store database credentials. For more information, see Use Secrets 
Manager secrets in Lambda functions.
Security at rest
Lambda always provides server-side encryption at rest with an AWS KMS key. By default, Lambda 
uses an AWS managed key. If this default behavior suits your workﬂow, you don't need to set 
up anything else. Lambda creates the AWS managed key in your account and manages the 
permissions for you. AWS doesn't charge you to use this key.
If you prefer, you can provide an AWS KMS customer managed key instead. You might do this 
to have control over rotation of the KMS key or to meet the requirements of your organization 
for managing KMS keys. When you use a customer managed key, only users in your account with 
access to the KMS key can view or manage environment variables on the function.
Customer managed keys incur standard AWS KMS charges. For more information, see AWS Key 
Management Service pricing.
Security in transit
Securing environment variables
227

AWS Lambda
Developer Guide
For additional security, you can enable helpers for encryption in transit, which ensures that your 
environment variables are encrypted client-side for protection in transit.
To conﬁgure encryption for your environment variables
1.
Use the AWS Key Management Service (AWS KMS) to create any customer managed keys for 
Lambda to use for server-side and client-side encryption. For more information, see Creating 
keys in the AWS Key Management Service Developer Guide.
2.
Using the Lambda console, navigate to the Edit environment variables page.
a.
Open the Functions page of the Lambda console.
b.
Choose a function.
c.
Choose Conﬁguration, then choose Environment variables from the left navigation bar.
d.
In the Environment variables section, choose Edit.
e.
Expand Encryption conﬁguration.
3.
(Optional) Enable console encryption helpers to use client-side encryption to protect your data 
in transit.
a.
Under Encryption in transit, choose Enable helpers for encryption in transit.
b.
For each environment variable that you want to enable console encryption helpers for, 
choose Encrypt next to the environment variable.
c.
Under AWS KMS key to encrypt in transit, choose a customer managed key that you 
created at the beginning of this procedure.
d.
Choose Execution role policy and copy the policy. This policy grants permission to your 
function's execution role to decrypt the environment variables.
Save this policy to use in the last step of this procedure.
e.
Add code to your function that decrypts the environment variables. To see an example, 
choose Decrypt secrets snippet.
4.
(Optional) Specify your customer managed key for encryption at rest.
a.
Choose Use a customer master key.
b.
Choose a customer managed key that you created at the beginning of this procedure.
5.
Choose Save.
6.
Set up permissions.
Securing environment variables
228

AWS Lambda
Developer Guide
If you're using a customer managed key with server-side encryption, grant permissions to 
any users or roles that you want to be able to view or manage environment variables on the 
function. For more information, see Managing permissions to your server-side encryption KMS 
key.
If you're enabling client-side encryption for security in transit, your function needs permission 
to call the kms:Decrypt API operation. Add the policy that you saved previously in this 
procedure to the function's execution role.
Managing permissions to your server-side encryption KMS key
No AWS KMS permissions are required for your user or the function's execution role to use the 
default encryption key. To use a customer managed key, you need permission to use the key. 
Lambda uses your permissions to create a grant on the key. This allows Lambda to use it for 
encryption.
• kms:ListAliases – To view keys in the Lambda console.
• kms:CreateGrant, kms:Encrypt – To conﬁgure a customer managed key on a function.
• kms:Decrypt – To view and manage environment variables that are encrypted with a customer 
managed key.
You can get these permissions from your AWS account or from a key's resource-based permissions 
policy. ListAliases is provided by the managed policies for Lambda. Key policies grant the 
remaining permissions to users in the Key users group.
Users without Decrypt permissions can still manage functions, but they can't view environment 
variables or manage them in the Lambda console. To prevent a user from viewing environment 
variables, add a statement to the user's permissions that denies access to the default key, a 
customer managed key, or all keys.
Example IAM policy – Deny access by key ARN
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
Securing environment variables
229

AWS Lambda
Developer Guide
        { 
            "Sid": "VisualEditor0", 
            "Effect": "Deny", 
            "Action": [ 
                "kms:Decrypt" 
            ], 
            "Resource": "arn:aws:kms:us-east-2:111122223333:key/3be10e2d-
xmpl-4be4-bc9d-0405a71945cc" 
        } 
    ]
}
For details on managing key permissions, see Key policies in AWS KMS in the AWS Key Management 
Service Developer Guide.
Securing environment variables
230

AWS Lambda
Developer Guide
Giving Lambda functions access to resources in an Amazon VPC
With Amazon Virtual Private Cloud (Amazon VPC), you can create private networks in your AWS 
account to host resources such as Amazon Elastic Compute Cloud (Amazon EC2) instances, Amazon 
Relational Database Service (Amazon RDS) instances, and Amazon ElastiCache instances. You 
can give your Lambda function access to resources hosted in an Amazon VPC by attaching your 
function to the VPC through the private subnets that contain the resources. Follow the instructions 
in the following sections to attach a Lambda function to an Amazon VPC using the Lambda 
console, the AWS Command Line Interface (AWS CLI), or AWS SAM.
Note
Every Lambda function runs inside a VPC that is owned and managed by the Lambda 
service. These VPCs are maintained automatically by Lambda and are not visible to 
customers. Conﬁguring your function to access other AWS resources in an Amazon VPC has 
no eﬀect on the Lambda-managed VPC your function runs inside.
Sections
• Required IAM permissions
• Attaching Lambda functions to an Amazon VPC in your AWS account
• Internet access when attached to a VPC
• IPv6 support
• Best practices for using Lambda with Amazon VPCs
• Understanding Hyperplane Elastic Network Interfaces (ENIs)
• Using IAM condition keys for VPC settings
• VPC tutorials
Required IAM permissions
To attach a Lambda function to an Amazon VPC in your AWS account, Lambda needs permissions 
to create and manage the network interfaces it uses to give your function access to the resources in 
the VPC.
Attaching functions to a VPC
231

AWS Lambda
Developer Guide
The network interfaces that Lambda creates are known as Hyperplane Elastic Network Interfaces, 
or Hyperplane ENIs. To learn more about these network interfaces, see the section called 
“Understanding Hyperplane Elastic Network Interfaces (ENIs)”.
You can give your function the permissions it needs by attaching the AWS managed policy
AWSLambdaVPCAccessExecutionRole to your function's execution role. When you create a new 
function in the Lambda console and attach it to a VPC, Lambda automatically adds this permissions 
policy for you.
If you prefer to create your own IAM permissions policy, make sure to add all of the following 
permissions:
• ec2:CreateNetworkInterface
• ec2:DescribeNetworkInterfaces – This action only works if it's allowed on all resources 
("Resource": "*").
• ec2:DescribeSubnets
• ec2:DeleteNetworkInterface – If you don't specify a resource ID for DeleteNetworkInterface
in the execution role, your function may not be able to access the VPC. Either specify a unique 
resource ID, or include all resource IDs, for example, "Resource": "arn:aws:ec2:us-
west-2:123456789012:*/*".
• ec2:AssignPrivateIpAddresses
• ec2:UnassignPrivateIpAddresses
Note that your function's role only needs these permissions to create the network interfaces, not 
to invoke your function. You can still invoke your function successfully when it’s attached to an 
Amazon VPC, even if you remove these permissions from your function’s execution role.
To attach your function to a VPC, Lambda also needs to verify network resources using your IAM 
user role. Ensure that your user role has the following IAM permissions:
• ec2:DescribeSecurityGroups
• ec2:DescribeSubnets
• ec2:DescribeVpcs
• ec2:getSecurityGroupsForVpc
Required IAM permissions
232

AWS Lambda
Developer Guide
Note
The Amazon EC2 permissions that you grant to your function's execution role are used 
by the Lambda service to attach your function to a VPC. However, you're also implicitly 
granting these permissions to your function's code. This means that your function code is 
able to make these Amazon EC2 API calls. For advice on following security best practices, 
see the section called “Security best practices”.
Attaching Lambda functions to an Amazon VPC in your AWS account
Attach your function to an Amazon VPC in your AWS account by using the Lambda console, the 
AWS CLI or AWS SAM. If you're using the AWS CLI or AWS SAM, or attaching an existing function to 
a VPC using the Lambda console, make sure that your function's execution role has the necessary 
permissions listed in the previous section.
Lambda functions can't connect directly to a VPC with  dedicated instance tenancy. To connect to 
resources in a dedicated VPC, peer it to a second VPC with default tenancy.
Lambda console
To attach a function to an Amazon VPC when you create it
1.
Open the Functions page of the Lambda console and choose Create function.
2.
Under Basic information, for Function name, enter a name for your function.
3.
Conﬁgure VPC settings for the function by doing the following:
a.
Expand Advanced settings.
b.
Select Enable VPC, and then select the VPC you want to attach the function to.
c.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack 
subnets.
d.
Choose the subnets and security groups to create the network interface for. If you 
selected Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must have an 
IPv4 CIDR block and an IPv6 CIDR block.
Attaching Lambda functions to an Amazon VPC in your AWS account
233

AWS Lambda
Developer Guide
Note
To access private resources, connect your function to private subnets. If your 
function needs internet access, see the section called “Internet access for VPC 
functions”. Connecting a function to a public subnet doesn't give it internet 
access or a public IP address.
4.
Choose Create function.
To attach an existing function to an Amazon VPC
1.
Open the Functions page of the Lambda console and select your function.
2.
Choose the Conﬁguration tab, then choose VPC.
3.
Choose Edit.
4.
Under VPC, select the Amazon VPC you want to attach your function to.
5.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack subnets.
6.
Choose the subnets and security groups to create the network interface for. If you selected
Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must have an IPv4 CIDR 
block and an IPv6 CIDR block.
Note
To access private resources, connect your function to private subnets. If your 
function needs internet access, see the section called “Internet access for VPC 
functions”. Connecting a function to a public subnet doesn't give it internet access 
or a public IP address.
7.
Choose Save.
AWS CLI
To attach a function to an Amazon VPC when you create it
•
To create a Lambda function and attach it to a VPC, run the following CLI create-
function command.
Attaching Lambda functions to an Amazon VPC in your AWS account
234

AWS Lambda
Developer Guide
aws lambda create-function --function-name my-function \
--runtime nodejs22.x --handler index.js --zip-file fileb://function.zip \
--role arn:aws:iam::123456789012:role/lambda-role \
--vpc-config 
 Ipv6AllowedForDualStack=true,SubnetIds=subnet-071f712345678e7c8,subnet-07fd123456788a03
Specify your own subnets and security groups and set Ipv6AllowedForDualStack to
true or false according to your use case.
To attach an existing function to an Amazon VPC
•
To attach an existing function to a VPC, run the following CLI update-function-
configuration command.
aws lambda update-function-configuration --function-name my-function \
--vpc-config Ipv6AllowedForDualStack=true, 
 SubnetIds=subnet-071f712345678e7c8,subnet-07fd123456788a036,SecurityGroupIds=sg-0859123
To unattach your function from a VPC
•
To unattach your function from a VPC, run the following update-function-
configurationCLI command with an empty list of VPC subnets and security groups.
aws lambda update-function-configuration --function-name my-function \
--vpc-config SubnetIds=[],SecurityGroupIds=[]
AWS SAM
To attach your function to a VPC
•
To attach a Lambda function to an Amazon VPC, add the VpcConfig property to your 
function deﬁnition as shown in the following example template. For more information 
about this property, see AWS::Lambda::Function VpcConﬁg in the AWS CloudFormation User 
Guide (the AWS SAM VpcConfig property is passed directly to the VpcConfig property of 
an AWS CloudFormation AWS::Lambda::Function resource).
Attaching Lambda functions to an Amazon VPC in your AWS account
235

AWS Lambda
Developer Guide
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Resources: 
  MyFunction: 
    Type: AWS::Serverless::Function 
    Properties: 
      CodeUri: ./lambda_function/ 
      Handler: lambda_function.handler 
      Runtime: python3.12 
      VpcConfig: 
        SecurityGroupIds: 
          - !Ref MySecurityGroup 
        SubnetIds: 
          - !Ref MySubnet1 
          - !Ref MySubnet2 
      Policies: 
        - AWSLambdaVPCAccessExecutionRole 
  MySecurityGroup: 
    Type: AWS::EC2::SecurityGroup 
    Properties: 
      GroupDescription: Security group for Lambda function 
      VpcId: !Ref MyVPC 
  MySubnet1: 
    Type: AWS::EC2::Subnet 
    Properties: 
      VpcId: !Ref MyVPC 
      CidrBlock: 10.0.1.0/24 
  MySubnet2: 
    Type: AWS::EC2::Subnet 
    Properties: 
      VpcId: !Ref MyVPC 
      CidrBlock: 10.0.2.0/24 
  MyVPC: 
    Type: AWS::EC2::VPC 
    Properties: 
      CidrBlock: 10.0.0.0/16
Attaching Lambda functions to an Amazon VPC in your AWS account
236

AWS Lambda
Developer Guide
For more information about conﬁguring your VPC in AWS SAM, see AWS::EC2::VPC in the
AWS CloudFormation User Guide.
Internet access when attached to a VPC
By default, Lambda functions have access to the public internet. When you attach your function 
to a VPC, it can only access resources available within that VPC. To give your function access to the 
internet, you also need to conﬁgure the VPC to have internet access. To learn more, see the section 
called “Internet access for VPC functions”.
IPv6 support
Your function can connect to resources in dual-stack VPC subnets over IPv6. This option is 
turned oﬀ by default. To allow outbound IPv6 traﬃc, use the console or the --vpc-config 
Ipv6AllowedForDualStack=true option with the create-function or update-function-
conﬁguration command.
Note
To allow outbound IPv6 traﬃc in a VPC, all of the subnets that are connected to the 
function must be dual-stack subnets. Lambda doesn't support outbound IPv6 connections 
for IPv6-only subnets in a VPC or outbound IPv6 connections for functions that are not 
connected to a VPC.
You can update your function code to explicitly connect to subnet resources over IPv6. The 
following Python example opens a socket and connects to an IPv6 server.
Example — Connect to IPv6 server
def connect_to_server(event, context): 
    server_address = event['host'] 
    server_port = event['port'] 
    message = event['message'] 
    run_connect_to_server(server_address, server_port, message)
def run_connect_to_server(server_address, server_port, message): 
    sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM, 0) 
Internet access when attached to a VPC
237

AWS Lambda
Developer Guide
    try: 
        # Send data 
        sock.connect((server_address, int(server_port), 0, 0)) 
        sock.sendall(message.encode()) 
        BUFF_SIZE = 4096 
        data = b'' 
        while True: 
            segment = sock.recv(BUFF_SIZE) 
            data += segment 
            # Either 0 or end of data 
            if len(segment) < BUFF_SIZE: 
                break 
        return data 
    finally: 
        sock.close()
Best practices for using Lambda with Amazon VPCs
To ensure that your Lambda VPC conﬁguration meets best practice guidelines, follow the advice in 
the following sections.
Security best practices
To attach your Lambda function to a VPC, you need to give your function’s execution role a number 
of Amazon EC2 permissions. These permissions are required to create the network interfaces your 
function uses to access the resources in the VPC. However, these permissions are also implicitly 
granted to your function’s code. This means that your function code has permission to make these 
Amazon EC2 API calls.
To follow the principle of least-privilege access, add a deny policy like the following example to 
your function’s execution role. This policy prevents your function from making calls to the Amazon 
EC2 APIs that the Lambda service uses to attach your function to a VPC.
JSON
{ 
    "Version": "2012-10-17", 
    "Statement": [ 
        { 
            "Effect": "Deny", 
Best practices for using Lambda with Amazon VPCs
238

AWS Lambda
Developer Guide
            "Action": [  
                 "ec2:CreateNetworkInterface", 
                 "ec2:DeleteNetworkInterface", 
                 "ec2:DescribeNetworkInterfaces", 
                 "ec2:DescribeSubnets", 
                 "ec2:DetachNetworkInterface", 
                 "ec2:AssignPrivateIpAddresses", 
                 "ec2:UnassignPrivateIpAddresses" 
            ], 
            "Resource": [ "*" ], 
            "Condition": { 
                "ArnEquals": { 
                    "lambda:SourceFunctionArn": [ 
                        "arn:aws:lambda:us-
west-2:123456789012:function:my_function" 
                    ] 
                } 
            } 
        } 
    ]
}
AWS provides security groups and network Access Control Lists (ACLs) to increase security in your 
VPC. Security groups control inbound and outbound traﬃc for your resources, and network ACLs 
control inbound and outbound traﬃc for your subnets. Security groups provide enough access 
control for most subnets. You can use network ACLs if you want an additional layer of security for 
your VPC. For general guidelines on security best practices when using Amazon VPCs, see Security 
best practices for your VPC in the Amazon Virtual Private Cloud User Guide.
Performance best practices
When you attach your function to a VPC, Lambda checks to see if there is an available network 
resource (Hyperplane ENI) it can use to connect to. Hyperplane ENIs are associated with a particular 
combination of security groups and VPC subnets. If you’ve already attached one function to a VPC, 
specifying the same subnets and security groups when you attach another function means that 
Lambda can share the network resources and avoid the need to create a new Hyperplane ENI. For 
more information about Hyperplane ENIs and their lifecycle, see the section called “Understanding 
Hyperplane Elastic Network Interfaces (ENIs)”.
Best practices for using Lambda with Amazon VPCs
239

AWS Lambda
Developer Guide
Understanding Hyperplane Elastic Network Interfaces (ENIs)
A Hyperplane ENI is a managed resource that acts as a network interface between your Lambda 
function and the resources you want your function to connect to. The Lambda service creates and 
manages these ENIs automatically when you attach your function to a VPC.
Hyperplane ENIs are not directly visible to you, and you don’t need to conﬁgure or manage them. 
However, knowing how they work can help you to understand your function’s behavior when you 
attach it to a VPC.
The ﬁrst time you attach a function to a VPC using a particular subnet and security group 
combination, Lambda creates a Hyperplane ENI. Other functions in your account that use the 
same subnet and security group combination can also use this ENI. Wherever possible, Lambda 
reuses existing ENIs to optimize resource utilization and minimize the creation of new ENIs. 
Each Hyperplane ENI supports up to 65,000 connections/ports. If the number of connections 
exceeds this limit, Lambda scales the number of ENIs automatically based on network traﬃc and 
concurrency requirements.
For new functions, while Lambda is creating a Hyperplane ENI, your function remains in the 
Pending state and you can’t invoke it. Your function transitions to the Active state only when the 
Hyperplane ENI is ready, which can take several minutes. For existing functions, you can’t perform 
additional operations that target the function, such as creating versions or updating the function’s 
code, but you can continue to invoke previous versions of the function.
As part of managing the ENI lifecycle, Lambda may delete and recreate ENIs to load balance 
network traﬃc across ENIs or to address issues found in ENI health-checks. Additionally, if a 
Lambda function remains idle for 30 days, Lambda reclaims any unused Hyperplane ENIs and sets 
the function state to Inactive. The next invocation attempt will fail, and the function re-enters 
the Pending state until Lambda completes the creation or allocation of a Hyperplane ENI. We 
recommend that your design doesn't rely on the persistence of ENIs.
When you update a function to remove its VPC conﬁguration, Lambda requires up to 20 minutes 
to delete the attached Hyperplane ENI. Lambda only deletes the ENI if no other function (or 
published function version) is using that Hyperplane ENI.
Lambda relies on permissions in the function  execution role to delete the Hyperplane ENI. If you 
delete the execution role before Lambda deletes the Hyperplane ENI, Lambda won't be able to 
delete the Hyperplane ENI. You can manually perform the deletion.
Understanding Hyperplane Elastic Network Interfaces (ENIs)
240

AWS Lambda
Developer Guide
Using IAM condition keys for VPC settings
You can use Lambda-speciﬁc condition keys for VPC settings to provide additional permission 
controls for your Lambda functions. For example, you can require that all functions in your 
organization are connected to a VPC. You can also specify the subnets and security groups that the 
function's users can and can't use.
Lambda supports the following condition keys in IAM policies:
• lambda:VpcIds – Allow or deny one or more VPCs.
• lambda:SubnetIds – Allow or deny one or more subnets.
• lambda:SecurityGroupIds – Allow or deny one or more security groups.
The Lambda API operations CreateFunction and UpdateFunctionConﬁguration support these 
condition keys. For more information about using condition keys in IAM policies, see IAM JSON 
Policy Elements: Condition in the IAM User Guide.
Tip
If your function already includes a VPC conﬁguration from a previous API request, you can 
send an UpdateFunctionConfiguration request without the VPC conﬁguration.
Example policies with condition keys for VPC settings
The following examples demonstrate how to use condition keys for VPC settings. After you create 
a policy statement with the desired restrictions, append the policy statement for the target user or 
role.
Ensure that users deploy only VPC-connected functions
To ensure that all users deploy only VPC-connected functions, you can deny function create and 
update operations that don't include a valid VPC ID.
Note that VPC ID is not an input parameter to the CreateFunction or
UpdateFunctionConfiguration request. Lambda retrieves the VPC ID value based on the 
subnet and security group parameters.
Using IAM condition keys for VPC settings
241

AWS Lambda
Developer Guide
JSON
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "EnforceVPCFunction", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Deny", 
      "Resource": "*", 
      "Condition": { 
        "Null": { 
           "lambda:VpcIds": "true" 
        } 
      } 
    } 
  ]
} 
         
Deny users access to speciﬁc VPCs, subnets, or security groups
To deny users access to speciﬁc VPCs, use StringEquals to check the value of the
lambda:VpcIds condition. The following example denies users access to vpc-1 and vpc-2.
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "EnforceOutOfVPC", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Deny", 
      "Resource": "*", 
      "Condition": { 
        "StringEquals": { 
Using IAM condition keys for VPC settings
242

AWS Lambda
Developer Guide
            "lambda:VpcIds": ["vpc-1", "vpc-2"] 
        } 
      } 
    }  
         
To deny users access to speciﬁc subnets, use StringEquals to check the value of the
lambda:SubnetIds condition. The following example denies users access to subnet-1 and
subnet-2.
{ 
      "Sid": "EnforceOutOfSubnet", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Deny", 
      "Resource": "*", 
      "Condition": { 
        "ForAnyValue:StringEquals": { 
            "lambda:SubnetIds": ["subnet-1", "subnet-2"] 
        } 
      } 
    } 
        
To deny users access to speciﬁc security groups, use StringEquals to check the value of the
lambda:SecurityGroupIds condition. The following example denies users access to sg-1 and
sg-2.
{ 
      "Sid": "EnforceOutOfSecurityGroups", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Deny", 
      "Resource": "*", 
      "Condition": { 
        "ForAnyValue:StringEquals": { 
            "lambda:SecurityGroupIds": ["sg-1", "sg-2"] 
        } 
Using IAM condition keys for VPC settings
243

AWS Lambda
Developer Guide
      } 
    } 
  ]
} 
         
Allow users to create and update functions with speciﬁc VPC settings
To allow users to access speciﬁc VPCs, use StringEquals to check the value of the
lambda:VpcIds condition. The following example allows users to access vpc-1 and vpc-2.
{ 
  "Version": "2012-10-17", 
  "Statement": [ 
    { 
      "Sid": "EnforceStayInSpecificVpc", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Allow", 
      "Resource": "*", 
      "Condition": { 
        "StringEquals": { 
            "lambda:VpcIds": ["vpc-1", "vpc-2"] 
        } 
      } 
    } 
         
To allow users to access speciﬁc subnets, use StringEquals to check the value of the
lambda:SubnetIds condition. The following example allows users to access subnet-1 and
subnet-2.
{ 
      "Sid": "EnforceStayInSpecificSubnets", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Allow", 
      "Resource": "*", 
Using IAM condition keys for VPC settings
244

AWS Lambda
Developer Guide
      "Condition": { 
        "ForAllValues:StringEquals": { 
            "lambda:SubnetIds": ["subnet-1", "subnet-2"] 
        } 
      } 
    } 
       
To allow users to access speciﬁc security groups, use StringEquals to check the value of the
lambda:SecurityGroupIds condition. The following example allows users to access sg-1 and
sg-2.
{ 
      "Sid": "EnforceStayInSpecificSecurityGroup", 
      "Action": [ 
          "lambda:CreateFunction", 
          "lambda:UpdateFunctionConfiguration" 
       ], 
      "Effect": "Allow", 
      "Resource": "*", 
      "Condition": { 
        "ForAllValues:StringEquals": { 
            "lambda:SecurityGroupIds": ["sg-1", "sg-2"] 
        } 
      } 
    } 
  ]
}  
         
VPC tutorials
In the following tutorials, you connect a Lambda function to resources in your VPC.
• Tutorial: Using a Lambda function to access Amazon RDS in an Amazon VPC
• Tutorial: Conﬁguring a Lambda function to access Amazon ElastiCache in an Amazon VPC
VPC tutorials
245

AWS Lambda
Developer Guide
Giving Lambda functions access to a resource in an Amazon 
VPC in another account
You can give your AWS Lambda function access to a resource in a Amazon VPC in Amazon Virtual 
Private Cloud managed by another account, without exposing either VPC to the internet. This 
access pattern allows you to share data with other organizations using AWS. Using this access 
pattern, you can share data between VPCs with a greater level of security and performance than 
over the internet. Conﬁgure your Lambda function to use a Amazon VPC peering connection to 
access these resources.
Warning
When you allow access between accounts or VPCs, check that your plan meets the security 
requirements of the respective organizations that manage these accounts. Following the 
instructions in this document will aﬀect the security posture of your resources.
In this tutorial, you connect two accounts together with a peering connection using IPv4. You 
conﬁgure a Lambda function that is not already connected to a Amazon VPC. You conﬁgure DNS 
resolution to connect your function to resources that do not provide static IPs. To adapt these 
instructions to other peering scenarios, consult the VPC Peering Guide.
Prerequisites
To give a Lambda function access to a resource in another acccount, you must have:
• A Lambda function, conﬁgured to authenticate with and then read from your resource.
• A resource in another account, such as an Amazon RDS cluster, available through Amazon VPC.
• Credentials for your Lambda function's account and your resource's account. If you are not 
authorized to use your resource's account, contact an authorized user to prepare that account.
• Permission to create and update a VPC (and supporting Amazon VPC resources) to associate with 
your Lambda function.
• Permission to update the execution role and VPC conﬁguration for your Lambda function.
• Permission to create a VPC peering connection in your Lambda function's account.
• Permission to accept a VPC peering connection in your resource's account.
Attaching functions to resources in another account
246

AWS Lambda
Developer Guide
• Permission to update the conﬁguration of your resource's VPC (and supporting Amazon VPC 
resources).
• Permission to invoke your Lambda function.
Create an Amazon VPC in your function's account
Create an Amazon VPC, subnets, route tables, and a security group in your Lambda function's 
account.
To create a VPC, subnets, and other VPC resources using the console
1.
Open the Amazon VPC Console at https://console.aws.amazon.com/vpc/.
2.
On the dashboard, choose Create VPC.
3.
For IPv4 CIDR block, provide a private CIDR block. Your CIDR block must not overlap with 
blocks used in your resource's VPC. Don't pick a block your resources' VPC uses to assign IPs 
to resources or a block already deﬁned in the route tables in your resources VPC. For more 
information about deﬁning appropriate CIDR blocks, see VPC CIDR blocks.
4.
Choose Customize AZs.
5.
Select the same AZs as your resource.
6.
For Number of public subnets, choose 0.
7.
For VPC endpoints, choose None.
8.
Choose Create VPC.
Grant VPC permissions to your function's execution role
Attach AWSLambdaVPCAccessExecutionRole to your function’s execution role to allow it to connect 
to VPCs.
To grant VPC permissions to your function's execution role
1.
Open the Functions page of the Lambda console.
2.
Choose the name of your function.
3.
Choose Conﬁguration.
4.
Choose Permissions.
Create an Amazon VPC in your function's account
247

AWS Lambda
Developer Guide
5.
Under Role name, choose the execution role.
6.
In the Permissions policies section, choose Add permissions.
7.
In the dropdown list, choose Attach policies.
8.
In the search box, enter AWSLambdaVPCAccessExecutionRole.
9.
To the left of the policy name, choose the checkbox.
10. Choose Add permissions.
To attach your function to your Amazon VPC
1.
Open the Functions page of the Lambda console.
2.
Choose the name of your function.
3.
Choose the Conﬁguration tab, then choose VPC.
4.
Choose Edit.
5.
Under VPC, select your VPC
6.
Under Subnets, choose your subnets.
7.
Under Security groups, choose the default security group for your VPC.
8.
Choose Save.
Create a VPC peering connection request
Create a VPC peering connection request from your function's VPC (the requester VPC) to your 
resource's VPC (the accepter VPC).
To request a VPC peering connection from your function's VPC
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Peering connections.
3.
Choose Create peering connection.
4.
For VPC ID (Requester), select your function's VPC.
5.
For Account ID, enter the ID of your resource's account.
6.
For VPC ID (Accepter), enter your resource's VPC.
Create a VPC peering connection request
248

AWS Lambda
Developer Guide
Prepare your resource's account
To create your peering connection and prepare your resource's VPC to use the connection, log in to 
your resource's account with a role that holds the permissions listed in the prerequisites. The steps 
to log in may be diﬀerent based on how the account is secured. For more information about how to 
sign in to an AWS account, see the AWS Sign-in User Guide. In your resource's account, perform the 
following procedures.
To accept the VPC peering connection request
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Peering connections.
3.
Select the pending VPC peering connection (the status is pending-acceptance).
4.
Choose Actions
5.
From the dropdown list, choose Accept request.
6.
When prompted for conﬁrmation, choose Accept request.
7.
Choose Modify my route tables now to add a route to the main route table for your VPC so 
that you can send and receive traﬃc across the peering connection.
Inspect the route tables for the resource's VPC. The route generated by Amazon VPC might not 
establish connectivity, based on how your resource's VPC is set up. Check for conﬂicts between the 
new route and existing conﬁguration for the VPC. For more information about troubleshooting, see
Troubleshoot a VPC peering connection in the Amazon Virtual Private Cloud VPC Peering Guide.
To update the security group for your resource
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Security groups.
3.
Select the security group for your resource.
4.
Choose Actions.
5.
From the dropdown list, choose Edit inbound rules.
6.
Choose Add rule.
7.
For Source enter your function's account ID and security group ID, separated by a forward 
slash (for example, 111122223333/sg-1a2b3c4d).
8.
Choose Edit outbound rules.
Prepare your resource's account
249

AWS Lambda
Developer Guide
9.
Check whether outbound traﬃc is restricted. Default VPC settings allow all outbound traﬃc. If 
outbound traﬃc is restricted, continue to the next step.
10. Choose Add rule.
11. For Destination enter your function's account ID and security group ID, separated by a forward 
slash (for example, 111122223333/sg-1a2b3c4d).
12. Choose Save rules.
To enable DNS resolution for your peering connection
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Peering connections.
3.
Select your peering connection.
4.
Choose Actions.
5.
Choose Edit DNS settings.
6.
Below Accepter DNS resolution, select Allow requester VPC to resolve DNS of accepter VPC 
hosts to private IP.
7.
Choose Save changes.
Update VPC conﬁguration in your function's account
Log in to your function's account, then update the VPC conﬁguration.
To add a route for your VPC peering connection
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Route tables.
3.
Select the check box next to the name of the route table for the subnet you associated with 
your function.
4.
Choose Actions.
5.
Choose Edit routes.
6.
Choose Add route.
7.
For Destination, enter the CIDR block for your resource's VPC.
8.
For Target, select your VPC peering connection.
9.
Choose Save changes.
Update VPC conﬁguration in your function's account
250

AWS Lambda
Developer Guide
For more information about considerations you may encounter while updating your route tables, 
consult Update your route tables for a VPC peering connection.
To update the security group for your Lambda function
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Security groups.
3.
Choose Actions.
4.
Choose Edit inbound rules.
5.
Choose Add rule.
6.
For Source enter your resource's account ID and security group ID, separated by a forward 
slash (for example, 111122223333/sg-1a2b3c4d).
7.
Choose Save rules.
To enable DNS resolution for your peering connection
1.
Open the https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Peering connections.
3.
Select your peering connection.
4.
Choose Actions.
5.
Choose Edit DNS settings.
6.
Below Requester DNS resolution, select Allow accepter VPC to resolve DNS of requester VPC 
hosts to private IP.
7.
Choose Save changes.
Test your function
To create a test event and inspect your function's output
1.
In the Code source pane, choose Test.
2.
Select Create new event.
3.
In the Event JSON panel, replace the default values with an input appropriate for your Lambda 
function.
4.
Choose Invoke.
Test your function
251

AWS Lambda
Developer Guide
5.
In the Execution results tab, conﬁrm that Response contains your expected output.
Additionally, you can check your function's logs to verify the logs are as you expect.
To view your function's invocation records in CloudWatch Logs
1.
Choose the Monitor tab.
2.
Choose View CloudWatch logs.
3.
In the Log streams tab, choose the log stream for your function's invocation.
4.
Conﬁrm your logs are as you expect.
Test your function
252

AWS Lambda
Developer Guide
Enable internet access for VPC-connected Lambda functions
By default, Lambda functions run in a Lambda-managed VPC that has internet access. To access 
resources in a VPC in your account, you can add a VPC conﬁguration to a function. This restricts the 
function to resources within that VPC, unless the VPC has internet access. This page explains how 
to provide internet access to VPC-connected Lambda functions.
I don't have a VPC yet
Create the VPC
The Create VPC workﬂow creates all VPC resources required for a Lambda function to access the 
public internet from a private subnet, including subnets, NAT gateway, internet gateway, and route 
table entries.
To create the VPC
1.
Open the Amazon VPC console at https://console.aws.amazon.com/vpc/.
2.
On the dashboard, choose Create VPC.
3.
For Resources to create, choose VPC and more.
4.
Conﬁgure the VPC
a.
For Name tag auto-generation, enter a name for the VPC.
b.
For IPv4 CIDR block, you can keep the default suggestion, or alternatively you can enter 
the CIDR block required by your application or network.
c.
If your application communicates by using IPv6 addresses, choose IPv6 CIDR block,
Amazon-provided IPv6 CIDR block.
5.
Conﬁgure the subnets
a.
For Number of Availability Zones, choose 2. We recommend at least two AZs for high 
availability.
b.
For Number of public subnets, choose 2.
c.
For Number of private subnets, choose 2.
d.
You can keep the default CIDR block for the public subnet, or alternatively you can expand
Customize subnet CIDR blocks and enter a CIDR block. For more information, see Subnet 
CIDR blocks .
6.
For NAT gateways, choose 1 per AZ to improve resiliency.
Internet access for VPC functions
253

AWS Lambda
Developer Guide
7.
For Egress only internet gateway, choose Yes if you opted to include an IPv6 CIDR block.
8.
For VPC endpoints, keep the default (S3 Gateway). There is no cost for this option. For more 
information, see Types of VPC endpoints for Amazon S3.
9.
For DNS options, keep the default settings.
10. Choose Create VPC.
Conﬁgure the Lambda function
To conﬁgure a VPC when you create a function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Under Basic information, for Function name, enter a name for your function.
4.
Expand Advanced settings.
5.
Select Enable VPC, and then choose a VPC.
6.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack subnets.
7.
For Subnets, select all private subnets. The private subnets can access the internet through the 
NAT gateway. Connecting a function to a public subnet doesn't give it internet access.
Note
If you selected Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must 
have an IPv4 CIDR block and an IPv6 CIDR block.
8.
For Security groups, select a security group that allows outbound traﬃc.
9.
Choose Create function.
Lambda automatically creates an execution role with the AWSLambdaVPCAccessExecutionRole
AWS managed policy. The permissions in this policy are required only to create elastic network 
interfaces for the VPC conﬁguration, not to invoke your function. To apply least-privilege 
permissions, you can remove the AWSLambdaVPCAccessExecutionRole policy from your execution 
role after you create the function and VPC conﬁguration. For more information, see Required IAM 
permissions.
Internet access for VPC functions
254

AWS Lambda
Developer Guide
To conﬁgure a VPC for an existing function
To add a VPC conﬁguration to an existing function, the function's execution role 
must have  permission to create and manage elastic network interfaces. The
AWSLambdaVPCAccessExecutionRole AWS managed policy includes the required permissions. To 
apply least-privilege permissions, you can remove the AWSLambdaVPCAccessExecutionRole policy 
from your execution role after you create the VPC conﬁguration.
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab, and then choose VPC.
4.
Under VPC, choose Edit.
5.
Select the VPC.
6.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack subnets.
7.
For Subnets, select all private subnets. The private subnets can access the internet through the 
NAT gateway. Connecting a function to a public subnet doesn't give it internet access.
Note
If you selected Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must 
have an IPv4 CIDR block and an IPv6 CIDR block.
8.
For Security groups, select a security group that allows outbound traﬃc.
9.
Choose Save.
Test the function
Use the following sample code to conﬁrm that your VPC-connected function can reach the public 
internet. If successful, the code returns a 200 status code. If unsuccessful, the function times out.
Node.js
1.
In the Code source pane on the Lambda console, paste the following code into the
index.mjs ﬁle. The function makes an HTTP GET request to a public endpoint and returns 
the HTTP response code to test if the function has access to the public internet.
Internet access for VPC functions
255

AWS Lambda
Developer Guide
Example — HTTP request with async/await
const url = "https://aws.amazon.com/";
export const handler = async(event) => { 
    try { 
        // fetch is available with Node.js 18 and later runtimes 
        const res = await fetch(url); 
        console.info("status", res.status); 
        return res.status; 
    } 
    catch (e) { 
        console.error(e); 
        return 500; 
    }
};
2.
In the DEPLOY section, choose Deploy to update your function's code:
3.
Choose the Test tab.
Internet access for VPC functions
256

AWS Lambda
Developer Guide
4.
Choose Test.
5.
The function returns a 200 status code. This means that the function has outbound 
internet access.
If the function can't reach the public internet, you get an error message like this:
{ 
  "errorMessage": "2024-04-11T17:22:20.857Z abe12jlc-640a-8157-0249-9be825c2y110 
 Task timed out after 3.01 seconds"
}
Python
1.
In the Code source pane on the Lambda console, paste the following code into the
lambda_function.py ﬁle. The function makes an HTTP GET request to a public endpoint 
and returns the HTTP response code to test if the function has access to the public internet.
Internet access for VPC functions
257

AWS Lambda
Developer Guide
import urllib.request
def lambda_handler(event, context): 
    try: 
        response = urllib.request.urlopen('https://aws.amazon.com') 
        status_code = response.getcode() 
        print('Response Code:', status_code) 
        return status_code 
    except Exception as e: 
        print('Error:', e) 
        raise e
2.
In the DEPLOY section, choose Deploy to update your function's code:
3.
Choose the Test tab.
4.
Choose Test.
Internet access for VPC functions
258

AWS Lambda
Developer Guide
5.
The function returns a 200 status code. This means that the function has outbound 
internet access.
If the function can't reach the public internet, you get an error message like this:
{ 
  "errorMessage": "2024-04-11T17:22:20.857Z abe12jlc-640a-8157-0249-9be825c2y110 
 Task timed out after 3.01 seconds"
}
I already have a VPC
If you already have a VPC but you need to conﬁgure public internet access for a Lambda function, 
follow these steps. This procedure assumes that your VPC has at least two subnets. If you don't 
have two subnets, see Create a subnet in the Amazon VPC User Guide.
Verify the route table conﬁguration
1.
Open the Amazon VPC console at https://console.aws.amazon.com/vpc/.
2.
Choose the VPC ID.
3.
Scroll down to the Resource map section. Note the route table mappings. Open each route 
table that is mapped to a subnet.
Internet access for VPC functions
259

AWS Lambda
Developer Guide
4.
Scroll down to the Routes tab. Review the routes to determine if your VPC has both of the 
following route tables. Each of these requirements must be satisﬁed by a separate route table.
• Internet-bound traﬃc (0.0.0.0/0 for IPv4, ::/0 for IPv6) is routed to an internet gateway 
(igw-xxxxxxxxxx). This means that the subnet associated with the route table is a public 
subnet.
Note
If your subnet doesn't have an IPv6 CIDR block, you will only see the IPv4 route 
(0.0.0.0/0).
Internet access for VPC functions
260

AWS Lambda
Developer Guide
Example public subnet route table
• Internet-bound traﬃc for IPv4 (0.0.0.0/0) is routed to a NAT gateway (nat-xxxxxxxxxx) 
that is associated with a public subnet. This means that the subnet is a private subnet that 
can access the internet through the NAT gateway.
Note
If your subnet has an IPv6 CIDR block, the route table must also route internet-
bound IPv6 traﬃc (::/0) to an egress-only internet gateway (eigw-xxxxxxxxxx). 
If your subnet doesn't have an IPv6 CIDR block, you will only see the IPv4 route 
(0.0.0.0/0).
Internet access for VPC functions
261

AWS Lambda
Developer Guide
Example private subnet route table
5.
Repeat the previous step until you have reviewed each route table associated with a subnet 
in your VPC and conﬁrmed that you have a route table with an internet gateway and a route 
table with a NAT gateway.
If you don't have two route tables, one with a route to an internet gateway and one with a 
route to a NAT gateway, follow these steps to create the missing resources and route table 
entries.
Create a route table
Follow these steps to create a route table and associate it with a subnet.
To create a custom route table using the Amazon VPC console
1.
Open the Amazon VPC console at https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Route tables.
3.
Choose Create route table.
4.
(Optional) For Name, enter a name for your route table.
5.
For VPC, choose your VPC.
6.
(Optional) To add a tag, choose Add new tag and enter the tag key and tag value.
7.
Choose Create route table.
Internet access for VPC functions
262

AWS Lambda
Developer Guide
8.
On the Subnet associations tab, choose Edit subnet associations.
9.
Select the check box for the subnet to associate with the route table.
10. Choose Save associations.
Create an internet gateway
Follow these steps to create an internet gateway, attach it to your VPC, and add it to your public 
subnet's route table.
To create an internet gateway
1.
Open the Amazon VPC console at https://console.aws.amazon.com/vpc/.
2.
In the navigation pane, choose Internet gateways.
3.
Choose Create internet gateway.
4.
(Optional) Enter a name for your internet gateway.
5.
(Optional) To add a tag, choose Add new tag and enter the tag key and value.
6.
Choose Create internet gateway.
7.
Choose Attach to a VPC from the banner at the top of the screen, select an available VPC, and 
then choose Attach internet gateway.
8.
Choose the VPC ID.
Internet access for VPC functions
263

AWS Lambda
Developer Guide
9.
Choose the VPC ID again to open the VPC details page.
10. Scroll down to the Resource map section and then choose a subnet. The subnet details are 
displayed in a new tab.
Internet access for VPC functions
264

AWS Lambda
Developer Guide
11. Choose the link under Route table.
12. Choose the Route table ID to open the route table details page.
Internet access for VPC functions
265

AWS Lambda
Developer Guide
13. Under Routes, choose Edit routes.
14. Choose Add route, and then enter 0.0.0.0/0 in the Destination box.
15. For Target, select Internet gateway, and then choose the internet gateway that you created 
earlier. If your subnet has an IPv6 CIDR block, you must also add a route for ::/0 to the same 
internet gateway.
Internet access for VPC functions
266

AWS Lambda
Developer Guide
16. Choose Save changes.
Create a NAT gateway
Follow these steps to create a NAT gateway, associate it with a public subnet, and then add it to 
your private subnet's route table.
To create a NAT gateway and associate it with a public subnet
1.
In the navigation pane, choose NAT gateways.
2.
Choose Create NAT gateway.
3.
(Optional) Enter a name for your NAT gateway.
4.
For Subnet, select a public subnet in your VPC. (A public subnet is a subnet that has a direct 
route to an internet gateway in its route table.)
Note
NAT gateways are associated with a public subnet, but the route table entry is in the 
private subnet.
5.
For Elastic IP allocation ID, select an elastic IP address or choose Allocate Elastic IP.
6.
Choose Create NAT gateway.
Internet access for VPC functions
267

AWS Lambda
Developer Guide
To add a route to the NAT gateway in the private subnet's route table
1.
In the navigation pane, choose Subnets.
2.
Select a private subnet in your VPC. (A private subnet is a subnet that doesn't have a route to 
an internet gateway in its route table.)
3.
Choose the link under Route table.
4.
Choose the Route table ID to open the route table details page.
5.
Scroll down and choose the Routes tab, then choose Edit routes
Internet access for VPC functions
268

AWS Lambda
Developer Guide
6.
Choose Add route, and then enter 0.0.0.0/0 in the Destination box.
7.
For Target, select NAT gateway, and then choose the NAT gateway that you created earlier.
8.
Choose Save changes.
Create an egress-only internet gateway (IPv6 only)
Follow these steps to create an egress-only internet gateway and add it to your private subnet's 
route table.
Internet access for VPC functions
269

AWS Lambda
Developer Guide
To create an egress-only internet gateway
1.
In the navigation pane, choose Egress-only internet gateways.
2.
Choose Create egress only internet gateway.
3.
(Optional) Enter a name.
4.
Select the VPC in which to create the egress-only internet gateway.
5.
Choose Create egress only internet gateway.
6.
Choose the link under Attached VPC ID.
7.
Choose the link under VPC ID to open the VPC details page.
8.
Scroll down to the Resource map section and then choose a private subnet. (A private subnet 
is a subnet that doesn't have a route to an internet gateway in its route table.) The subnet 
details are displayed in a new tab.
9.
Choose the link under Route table.
Internet access for VPC functions
270

AWS Lambda
Developer Guide
10. Choose the Route table ID to open the route table details page.
11. Under Routes, choose Edit routes.
12. Choose Add route, and then enter ::/0 in the Destination box.
Internet access for VPC functions
271

AWS Lambda
Developer Guide
13. For Target, select Egress Only Internet Gateway, and then choose the gateway that you 
created earlier.
14. Choose Save changes.
Conﬁgure the Lambda function
To conﬁgure a VPC when you create a function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Under Basic information, for Function name, enter a name for your function.
4.
Expand Advanced settings.
5.
Select Enable VPC, and then choose a VPC.
6.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack subnets.
7.
For Subnets, select all private subnets. The private subnets can access the internet through the 
NAT gateway. Connecting a function to a public subnet doesn't give it internet access.
Note
If you selected Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must 
have an IPv4 CIDR block and an IPv6 CIDR block.
8.
For Security groups, select a security group that allows outbound traﬃc.
9.
Choose Create function.
Internet access for VPC functions
272

AWS Lambda
Developer Guide
Lambda automatically creates an execution role with the AWSLambdaVPCAccessExecutionRole
AWS managed policy. The permissions in this policy are required only to create elastic network 
interfaces for the VPC conﬁguration, not to invoke your function. To apply least-privilege 
permissions, you can remove the AWSLambdaVPCAccessExecutionRole policy from your execution 
role after you create the function and VPC conﬁguration. For more information, see Required IAM 
permissions.
To conﬁgure a VPC for an existing function
To add a VPC conﬁguration to an existing function, the function's execution role 
must have  permission to create and manage elastic network interfaces. The
AWSLambdaVPCAccessExecutionRole AWS managed policy includes the required permissions. To 
apply least-privilege permissions, you can remove the AWSLambdaVPCAccessExecutionRole policy 
from your execution role after you create the VPC conﬁguration.
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose the Conﬁguration tab, and then choose VPC.
4.
Under VPC, choose Edit.
5.
Select the VPC.
6.
(Optional) To allow outbound IPv6 traﬃc, select Allow IPv6 traﬃc for dual-stack subnets.
7.
For Subnets, select all private subnets. The private subnets can access the internet through the 
NAT gateway. Connecting a function to a public subnet doesn't give it internet access.
Note
If you selected Allow IPv6 traﬃc for dual-stack subnets, all selected subnets must 
have an IPv4 CIDR block and an IPv6 CIDR block.
8.
For Security groups, select a security group that allows outbound traﬃc.
9.
Choose Save.
Test the function
Use the following sample code to conﬁrm that your VPC-connected function can reach the public 
internet. If successful, the code returns a 200 status code. If unsuccessful, the function times out.
Internet access for VPC functions
273

AWS Lambda
Developer Guide
Node.js
1.
In the Code source pane on the Lambda console, paste the following code into the
index.mjs ﬁle. The function makes an HTTP GET request to a public endpoint and returns 
the HTTP response code to test if the function has access to the public internet.
Example — HTTP request with async/await
const url = "https://aws.amazon.com/";
export const handler = async(event) => { 
    try { 
        // fetch is available with Node.js 18 and later runtimes 
        const res = await fetch(url); 
        console.info("status", res.status); 
        return res.status; 
    } 
    catch (e) { 
        console.error(e); 
        return 500; 
    }
};
2.
In the DEPLOY section, choose Deploy to update your function's code:
3.
Choose the Test tab.
Internet access for VPC functions
274

AWS Lambda
Developer Guide
4.
Choose Test.
5.
The function returns a 200 status code. This means that the function has outbound 
internet access.
If the function can't reach the public internet, you get an error message like this:
{ 
  "errorMessage": "2024-04-11T17:22:20.857Z abe12jlc-640a-8157-0249-9be825c2y110 
 Task timed out after 3.01 seconds"
}
Python
1.
In the Code source pane on the Lambda console, paste the following code into the
lambda_function.py ﬁle. The function makes an HTTP GET request to a public endpoint 
and returns the HTTP response code to test if the function has access to the public internet.
Internet access for VPC functions
275

AWS Lambda
Developer Guide
import urllib.request
def lambda_handler(event, context): 
    try: 
        response = urllib.request.urlopen('https://aws.amazon.com') 
        status_code = response.getcode() 
        print('Response Code:', status_code) 
        return status_code 
    except Exception as e: 
        print('Error:', e) 
        raise e
2.
In the DEPLOY section, choose Deploy to update your function's code:
3.
Choose the Test tab.
4.
Choose Test.
Internet access for VPC functions
276

AWS Lambda
Developer Guide
5.
The function returns a 200 status code. This means that the function has outbound 
internet access.
If the function can't reach the public internet, you get an error message like this:
{ 
  "errorMessage": "2024-04-11T17:22:20.857Z abe12jlc-640a-8157-0249-9be825c2y110 
 Task timed out after 3.01 seconds"
}
Internet access for VPC functions
277

AWS Lambda
Developer Guide
Connecting inbound interface VPC endpoints for Lambda
If you use Amazon Virtual Private Cloud (Amazon VPC) to host your AWS resources, you can 
establish a connection between your VPC and Lambda. You can use this connection to invoke your 
Lambda function without crossing the public internet.
To establish a private connection between your VPC and Lambda, create an interface VPC 
endpoint. Interface endpoints are powered by AWS PrivateLink, which enables you to privately 
access Lambda APIs without an internet gateway, NAT device, VPN connection, or AWS Direct 
Connect connection. Instances in your VPC don't need public IP addresses to communicate with 
Lambda APIs. Traﬃc between your VPC and Lambda does not leave the AWS network.
Each interface endpoint is represented by one or more elastic network interfaces in your subnets. A 
network interface provides a private IP address that serves as an entry point for traﬃc to Lambda.
Sections
• Considerations for Lambda interface endpoints
• Creating an interface endpoint for Lambda
• Creating an interface endpoint policy for Lambda
Considerations for Lambda interface endpoints
Before you set up an interface endpoint for Lambda, be sure to review Interface endpoint 
properties and limitations in the Amazon VPC User Guide.
You can call any of the Lambda API operations from your VPC. For example, you can invoke the 
Lambda function by calling the Invoke API from within your VPC. For the full list of Lambda APIs, 
see Actions in the Lambda API reference.
use1-az3 is a limited capacity Region for Lambda VPC functions. You shouldn't use subnets in this 
availability zone with your Lambda functions because this can result in reduced zonal redundancy 
in the event of an outage.
Keep-alive for persistent connections
Lambda purges idle connections over time, so you must use a keep-alive directive to maintain 
persistent connections. Attempting to reuse an idle connection when invoking a function results in 
a connection error. To maintain your persistent connection, use the keep-alive directive associated 
Inbound networking
278

AWS Lambda
Developer Guide
with your runtime. For an example, see Reusing Connections with Keep-Alive in Node.js in the AWS 
SDK for JavaScript Developer Guide.
Billing Considerations
There is no additional cost to access a Lambda function through an interface endpoint. For more 
Lambda pricing information, see AWS Lambda Pricing.
Standard pricing for AWS PrivateLink applies to interface endpoints for Lambda. Your AWS account 
is billed for every hour an interface endpoint is provisioned in each Availability Zone and for data 
processed through the interface endpoint. For more interface endpoint pricing information, see
AWS PrivateLink pricing.
VPC Peering Considerations
You can connect other VPCs to the VPC with interface endpoints using VPC peering. VPC peering is 
a networking connection between two VPCs. You can establish a VPC peering connection between 
your own two VPCs, or with a VPC in another AWS account. The VPCs can also be in two diﬀerent 
AWS Regions.
Traﬃc between peered VPCs stays on the AWS network and does not traverse the public internet. 
Once VPCs are peered, resources like Amazon Elastic Compute Cloud (Amazon EC2) instances, 
Amazon Relational Database Service (Amazon RDS) instances, or VPC-enabled Lambda functions in 
both VPCs can access the Lambda API through interface endpoints created in the one of the VPCs.
Creating an interface endpoint for Lambda
You can create an interface endpoint for Lambda using either the Amazon VPC console or the AWS 
Command Line Interface (AWS CLI). For more information, see Creating an interface endpoint in 
the Amazon VPC User Guide.
To create an interface endpoint for Lambda (console)
1.
Open the Endpoints page of the Amazon VPC console.
2.
Choose Create Endpoint.
3.
For Service category, verify that AWS services is selected.
4.
For Service Name, choose com.amazonaws.region.lambda. Verify that the Type is Interface.
5.
Choose a VPC and subnets.
Creating an interface endpoint for Lambda
279

AWS Lambda
Developer Guide
6.
To enable private DNS for the interface endpoint, select the Enable DNS Name check box. We 
recommend that you enable private DNS names for your VPC endpoints for AWS services. This 
ensures that requests that use the public service endpoints, such as requests made through an 
AWS SDK, resolve to your VPC endpoint.
7.
For Security group, choose one or more security groups.
8.
Choose Create endpoint.
To use the private DNS option, you must set the enableDnsHostnames and
enableDnsSupportattributes of your VPC. For more information, see Viewing and updating 
DNS support for your VPC in the Amazon VPC User Guide. If you enable private DNS for the 
interface endpoint, you can make API requests to Lambda using its default DNS name for the 
Region, for example, lambda.us-east-1.amazonaws.com. For more service endpoints, see
Service endpoints and quotas in the AWS General Reference.
For more information, see Accessing a service through an interface endpoint in the Amazon VPC 
User Guide.
For information about creating and conﬁguring an endpoint using AWS CloudFormation, see the
AWS::EC2::VPCEndpoint resource in the AWS CloudFormation User Guide.
To create an interface endpoint for Lambda (AWS CLI)
Use the create-vpc-endpoint command and specify the VPC ID, VPC endpoint type (interface), 
service name, subnets that will use the endpoint, and security groups to associate with the 
endpoint's network interfaces. For example:
aws ec2 create-vpc-endpoint  
  --vpc-id vpc-ec43eb89
  --vpc-endpoint-type Interface 
  --service-name com.amazonaws.us-east-1.lambda 
  --subnet-id subnet-abababab 
  --security-group-id sg-1a2b3c4d
Creating an interface endpoint policy for Lambda
To control who can use your interface endpoint and which Lambda functions the user can access, 
you can attach an endpoint policy to your endpoint. The policy speciﬁes the following information:
• The principal that can perform actions.
Creating an interface endpoint policy for Lambda
280

AWS Lambda
Developer Guide
• The actions that the principal can perform.
• The resources on which the principal can perform actions.
For more information, see Controlling access to services with VPC endpoints in the Amazon VPC 
User Guide.
Example: Interface endpoint policy for Lambda actions
The following is an example of an endpoint policy for Lambda. When attached to an endpoint, this 
policy allows user MyUser to invoke the function my-function.
Note
You need to include both the qualiﬁed and the unqualiﬁed function ARN in the resource.
{ 
   "Statement":[ 
      { 
         "Principal": 
         {  
             "AWS": "arn:aws:iam::111122223333:user/MyUser"  
         }, 
         "Effect":"Allow", 
         "Action":[ 
            "lambda:InvokeFunction" 
         ], 
         "Resource": [ 
               "arn:aws:lambda:us-east-2:123456789012:function:my-function", 
               "arn:aws:lambda:us-east-2:123456789012:function:my-function:*" 
            ] 
      } 
   ]
}
Creating an interface endpoint policy for Lambda
281

AWS Lambda
Developer Guide
Conﬁguring ﬁle system access for Lambda functions
You can conﬁgure a function to mount an Amazon Elastic File System (Amazon EFS) ﬁle system 
to a local directory. With Amazon EFS, your function code can access and modify shared resources 
safely and at high concurrency.
Sections
• Execution role and user permissions
• Conﬁguring a ﬁle system and access point
• Connecting to a ﬁle system (console)
Execution role and user permissions
If the ﬁle system doesn't have a user-conﬁgured AWS Identity and Access Management (IAM) 
policy, EFS uses a default policy that grants full access to any client that can connect to the ﬁle 
system using a ﬁle system mount target. If the ﬁle system has a user-conﬁgured IAM policy, your 
function's execution role must have the correct elasticfilesystem permissions.
Execution role permissions
• elasticﬁlesystem:ClientMount
• elasticﬁlesystem:ClientWrite (not required for read-only connections)
These permissions are included in the AmazonElasticFileSystemClientReadWriteAccess managed 
policy. Additionally, your execution role must have the permissions required to connect to the ﬁle 
system's VPC.
When you conﬁgure a ﬁle system, Lambda uses your permissions to verify mount targets. To 
conﬁgure a function to connect to a ﬁle system, your user needs the following permissions:
User permissions
• elasticﬁlesystem:DescribeMountTargets
File system
282

AWS Lambda
Developer Guide
Conﬁguring a ﬁle system and access point
Create a ﬁle system in Amazon EFS with a mount target in every Availability Zone that your 
function connects to. For performance and resilience, use at least two Availability Zones. For 
example, in a simple conﬁguration you could have a VPC with two private subnets in separate 
Availability Zones. The function connects to both subnets and a mount target is available in each. 
Ensure that NFS traﬃc (port 2049) is allowed by the security groups used by the function and 
mount targets.
Note
When you create a ﬁle system, you choose a performance mode that can't be changed later.
General purpose mode has lower latency, and Max I/O mode supports a higher maximum 
throughput and IOPS. For help choosing, see Amazon EFS performance in the Amazon 
Elastic File System User Guide.
An access point connects each instance of the function to the right mount target for the 
Availability Zone it connects to. For best performance, create an access point with a non-root path, 
and limit the number of ﬁles that you create in each directory. The following example creates a 
directory named my-function on the ﬁle system and sets the owner ID to 1001 with standard 
directory permissions (755).
Example access point conﬁguration
• Name – files
• User ID – 1001
• Group ID – 1001
• Path – /my-function
• Permissions – 755
• Owner user ID – 1001
• Group user ID – 1001
When a function uses the access point, it is given user ID 1001 and has full access to the directory.
For more information, see the following topics in the Amazon Elastic File System User Guide:
Conﬁguring a ﬁle system and access point
283

AWS Lambda
Developer Guide
• Creating resources for Amazon EFS
• Working with users, groups, and permissions
Connecting to a ﬁle system (console)
A function connects to a ﬁle system over the local network in a VPC. The subnets that your 
function connects to can be the same subnets that contain mount points for your ﬁle system, or 
subnets in the same Availability Zone that can route NFS traﬃc (port 2049) to the ﬁle system.
Note
If your function is not already connected to a VPC, see Giving Lambda functions access to 
resources in an Amazon VPC.
To conﬁgure ﬁle system access
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose Conﬁguration and then choose File systems.
4.
Under File system, choose Add ﬁle system.
5.
Conﬁgure the following properties:
• EFS ﬁle system – The access point for a ﬁle system in the same VPC.
• Local mount path – The location where the ﬁle system is mounted on the Lambda function, 
starting with /mnt/.
Pricing
Amazon EFS charges for storage and throughput, with rates that vary by storage class. For 
details, see Amazon EFS pricing.
Lambda charges for data transfer between VPCs. This only applies if your function's VPC is 
peered to another VPC with a ﬁle system. The rates are the same as for Amazon EC2 data 
transfer between VPCs in the same Region. For details, see Lambda pricing.
Connecting to a ﬁle system (console)
284

AWS Lambda
Developer Guide
Create an alias for a Lambda function
You can create aliases for your Lambda function. A Lambda alias is a pointer to a function version 
that you can update. The function's users can access the function version using the alias Amazon 
Resource Name (ARN). When you deploy a new version, you can update the alias to use the new 
version, or split traﬃc between two versions.
Console
To create an alias using the console
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose Aliases and then choose Create alias.
4.
On the Create alias page, do the following:
a.
Enter a Name for the alias.
b.
(Optional) Enter a Description for the alias.
c.
For Version, choose a function version that you want the alias to point to.
d.
(Optional) To conﬁgure routing on the alias, expand Weighted alias. For more 
information, see Implement Lambda canary deployments using a weighted alias.
e.
Choose Save.
AWS CLI
To create an alias using the AWS Command Line Interface (AWS CLI), use the create-alias
command.
aws lambda create-alias \ 
  --function-name my-function \ 
  --name alias-name \ 
  --function-version version-number \ 
  --description " "
To change an alias to point a new version of the function, use the update-alias command.
aws lambda update-alias \ 
  --function-name my-function \ 
Aliases
285

AWS Lambda
Developer Guide
  --name alias-name \ 
  --function-version version-number
To delete an alias, use the delete-alias command.
aws lambda delete-alias \ 
  --function-name my-function \ 
  --name alias-name
The AWS CLI commands in the preceding steps correspond to the following Lambda API 
operations:
• CreateAlias
• UpdateAlias
• DeleteAlias
Aliases
286

AWS Lambda
Developer Guide
Using Lambda aliases in event sources and permissions policies
Each alias has a unique ARN. An alias can point only to a function version, not to another alias. You 
can update an alias to point to a new version of the function.
Event sources such as Amazon Simple Storage Service (Amazon S3) invoke your Lambda function. 
These event sources maintain a mapping that identiﬁes the function to invoke when events occur. 
If you specify a Lambda function alias in the mapping conﬁguration, you don't need to update the 
mapping when the function version changes. For more information, see How Lambda processes 
records from stream and queue-based event sources.
In a resource policy, you can grant permissions for event sources to use your Lambda function. 
If you specify an alias ARN in the policy, you don't need to update the policy when the function 
version changes.
Resource policies
You can use a resource-based policy to give a service, resource, or account access to your function. 
The scope of that permission depends on whether you apply it to an alias, a version, or the entire 
function. For example, if you use an alias name (such as helloworld:PROD), the permission allows 
you to invoke the helloworld function using the alias ARN (helloworld:PROD).
If you attempt to invoke the function without an alias or a speciﬁc version, then you get a 
permission error. This permission error still occurs even if you attempt to directly invoke the 
function version associated with the alias.
For example, the following AWS CLI command grants Amazon S3 permissions to invoke the PROD 
alias of the helloworld function when Amazon S3 is acting on behalf of amzn-s3-demo-
bucket.
aws lambda add-permission \ 
  --function-name helloworld \ 
  --qualifier PROD \ 
  --statement-id 1 \ 
  --principal s3.amazonaws.com \ 
  --action lambda:InvokeFunction \ 
  --source-arn arn:aws:s3:::amzn-s3-demo-bucket \ 
  --source-account 123456789012
For more information about using resource names in policies, see Fine-tuning the Resources and 
Conditions sections of policies.
Using aliases
287

AWS Lambda
Developer Guide
Implement Lambda canary deployments using a weighted alias
You can use a weighted alias to split traﬃc between two diﬀerent versions of the same function. 
With this approach, you can test new versions of your functions with a small percentage of traﬃc 
and quickly roll back if necessary. This is known as a canary deployment. Canary deployments diﬀer 
from blue/green deployments by exposing the new version to only a portion of requests rather 
than switching all traﬃc at once.
You can point an alias to a maximum of two Lambda function versions. The versions must meet the 
following criteria:
• Both versions must have the same execution role.
• Both versions must have the same dead-letter queue conﬁguration, or no dead-letter queue 
conﬁguration.
• Both versions must be published. The alias cannot point to $LATEST.
Note
Lambda uses a simple probabilistic model to distribute the traﬃc between the two function 
versions. At low traﬃc levels, you might see a high variance between the conﬁgured and 
actual percentage of traﬃc on each version. If your function uses provisioned concurrency, 
you can avoid spillover invocations by conﬁguring a higher number of provisioned 
concurrency instances during the time that alias routing is active.
Create a weighted alias
Console
To conﬁgure routing on an alias using the console
Note
Verify that the function has at least two published versions. To create additional 
versions, follow the instructions in Creating function versions.
1.
Open the Functions page of the Lambda console.
Weighted aliases
288

AWS Lambda
Developer Guide
2.
Choose a function.
3.
Choose Aliases and then choose Create alias.
4.
On the Create alias page, do the following:
a.
Enter a Name for the alias.
b.
(Optional) Enter a Description for the alias.
c.
For Version, choose the ﬁrst function version that you want the alias to point to.
d.
Expand Weighted alias.
e.
For Additional version, choose the second function version that you want the alias to 
point to.
f.
For Weight (%), enter a weight value for the function. Weight is the percentage of 
traﬃc that is assigned to that version when the alias is invoked. The ﬁrst version 
receives the residual weight. For example, if you specify 10 percent to Additional 
version, the ﬁrst version is assigned 90 percent automatically.
g.
Choose Save.
AWS CLI
Use the create-alias and update-alias AWS CLI commands to conﬁgure the traﬃc weights 
between two function versions. When you create or update the alias, you specify the traﬃc 
weight in the routing-config parameter.
The following example creates a Lambda function alias named routing-alias that points 
to version 1 of the function. Version 2 of the function receives 3 percent of the traﬃc. The 
remaining 97 percent of traﬃc is routed to version 1.
aws lambda create-alias \ 
  --name routing-alias \ 
  --function-name my-function \ 
  --function-version 1  \ 
  --routing-config AdditionalVersionWeights={"2"=0.03}
Use the update-alias command to increase the percentage of incoming traﬃc to version 2. 
In the following example, you increase the traﬃc to 5 percent.
aws lambda update-alias \ 
  --name routing-alias \ 
Weighted aliases
289

AWS Lambda
Developer Guide
  --function-name my-function \ 
  --routing-config AdditionalVersionWeights={"2"=0.05}
To route all traﬃc to version 2, use the update-alias command to change the function-
version property to point the alias to version 2. The command also resets the routing 
conﬁguration.
aws lambda update-alias \ 
  --name routing-alias \ 
  --function-name my-function  \ 
  --function-version 2 \ 
  --routing-config AdditionalVersionWeights={}
The AWS CLI commands in the preceding steps correspond to the following Lambda API 
operations:
• CreateAlias
• UpdateAlias
Determining which version was invoked
When you conﬁgure traﬃc weights between two function versions, there are two ways to 
determine the Lambda function version that has been invoked:
• CloudWatch Logs – Lambda automatically emits a START log entry that contains the invoked 
version ID for every function invocation. Example:
START RequestId: 1dh194d3759ed-4v8b-a7b4-1e541f60235f Version: 2
For alias invocations, Lambda uses the ExecutedVersion dimension to ﬁlter the metric data by 
the invoked version. For more information, see Viewing metrics for Lambda functions.
• Response payload (synchronous invocations) – Responses to synchronous function invocations 
include an x-amz-executed-version header to indicate which function version has been 
invoked.
Create a rolling deployment with weighted aliases
Use AWS CodeDeploy and AWS Serverless Application Model (AWS SAM) to create a rolling 
deployment that automatically detects changes to your function code, deploys a new version of 
Weighted aliases
290

AWS Lambda
Developer Guide
your function, and gradually increase the amount of traﬃc ﬂowing to the new version. The amount 
of traﬃc and rate of increase are parameters that you can conﬁgure.
In a rolling deployment, AWS SAM performs these tasks:
• Conﬁgures your Lambda function and creates an alias. The weighted alias routing conﬁguration 
is the underlying capability that implements the rolling deployment.
• Creates a CodeDeploy application and deployment group. The deployment group manages the 
rolling deployment and the rollback, if needed.
• Detects when you create a new version of your Lambda function.
• Triggers CodeDeploy to start the deployment of the new version.
Example AWS SAM template
The following example shows an AWS SAM template for a simple rolling deployment.
AWSTemplateFormatVersion : '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: A sample SAM template for deploying Lambda functions
Resources:
# Details about the myDateTimeFunction Lambda function 
  myDateTimeFunction: 
    Type: AWS::Serverless::Function
    Properties: 
      Handler: myDateTimeFunction.handler 
      Runtime: nodejs18.x
# Creates an alias named "live" for the function, and automatically publishes when you 
 update the function. 
      AutoPublishAlias: live 
      DeploymentPreference:
# Specifies the deployment configuration 
          Type: Linear10PercentEvery2Minutes
This template deﬁnes a Lambda function named myDateTimeFunction with the following 
properties.
Weighted aliases
291

AWS Lambda
Developer Guide
AutoPublishAlias
The AutoPublishAlias property creates an alias named live. In addition, the AWS SAM 
framework automatically detects when you save new code for the function. The framework 
then publishes a new function version and updates the live alias to point to the new version.
DeploymentPreference
The DeploymentPreference property determines the rate at which the CodeDeploy 
application shifts traﬃc from the original version of the Lambda function to the new version. 
The value Linear10PercentEvery2Minutes shifts an additional ten percent of the traﬃc to 
the new version every two minutes.
For a list of the predeﬁned deployment conﬁgurations, see Deployment conﬁgurations.
For more information on how to create rolling deployments with CodeDeploy and AWS SAM, see 
the following:
• Tutorial: Deploy an updated Lambda function with CodeDeploy and the AWS Serverless 
Application Model
• Deploying serverless applications gradually with AWS SAM
Weighted aliases
292

AWS Lambda
Developer Guide
Manage Lambda function versions
You can use versions to manage the deployment of your functions. For example, you can publish a 
new version of a function for beta testing without aﬀecting users of the stable production version. 
Lambda creates a new version of your function each time that you publish the function. The new 
version is a copy of the unpublished version of the function. The unpublished version is named
$LATEST.
Importantly, any time you deploy your function code, you overwrite the current code in $LATEST. 
To save the current iteration of $LATEST, create a new function version. If $LATEST is identical to a 
previously published version, you won't be able to create a new version until you deploy changes to
$LATEST. These changes can include updating the code, or modifying the function conﬁguration 
settings.
After you publish a function version, its code, runtime, architecture, memory, layers, and most 
other conﬁguration settings are immutable. This means that you can't change these settings 
without publishing a new version from $LATEST. You can conﬁgure the following items for a 
published function version:
• Triggers
• Destinations
• Provisioned concurrency
• Asynchronous invocation
• Database connections and proxies
Note
When using runtime management controls with Auto mode, the runtime version used by 
the function version is updated automatically. When using Function update or Manual
mode, the runtime version is not updated. For more information, see the section called 
“Runtime version updates”.
Sections
• Creating function versions
• Using versions
Versions
293

AWS Lambda
Developer Guide
• Granting permissions
Creating function versions
You can change the function code and settings only on the unpublished version of a function. 
When you publish a version, Lambda locks the code and most of the settings to maintain a 
consistent experience for users of that version.
You can create a function version using the Lambda console.
To create a new function version
1.
Open the Functions page of the Lambda console.
2.
Choose a function and then choose the Versions tab.
3.
On the versions conﬁguration page, choose Publish new version.
4.
(Optional) Enter a version description.
5.
Choose Publish.
Alternatively, you can publish a version of a function using the PublishVersion API operation.
The following AWS CLI command publishes a new version of a function. The response returns 
conﬁguration information about the new version, including the version number and the function 
ARN with the version suﬃx.
aws lambda publish-version --function-name my-function
You should see the following output:
{ 
  "FunctionName": "my-function", 
  "FunctionArn": "arn:aws:lambda:us-east-2:123456789012:function:my-function:1", 
  "Version": "1", 
  "Role": "arn:aws:iam::123456789012:role/lambda-role", 
  "Handler": "function.handler", 
  "Runtime": "nodejs22.x", 
  ...
}
Creating function versions
294

AWS Lambda
Developer Guide
Note
Lambda assigns monotonically increasing sequence numbers for versioning. Lambda never 
reuses version numbers, even after you delete and recreate a function.
Using versions
You can reference your Lambda function using either a qualiﬁed ARN or an unqualiﬁed ARN.
• Qualiﬁed ARN – The function ARN with a version suﬃx. The following example refers to version 
42 of the helloworld function.
arn:aws:lambda:aws-region:acct-id:function:helloworld:42
• Unqualiﬁed ARN – The function ARN without a version suﬃx.
arn:aws:lambda:aws-region:acct-id:function:helloworld
You can use a qualiﬁed or an unqualiﬁed ARN in all relevant API operations. However, you can't use 
an unqualiﬁed ARN to create an alias.
If you decide not to publish function versions, you can invoke the function using either the 
qualiﬁed or unqualiﬁed ARN in your event source mapping. When you invoke a function using an 
unqualiﬁed ARN, Lambda implicitly invokes $LATEST.
Lambda publishes a new function version only if the code has never been published, or if the code 
has changed from the last published version. If there is no change, the function version remains at 
the last published version.
The qualiﬁed ARN for each Lambda function version is unique. After you publish a version, you 
can't change the ARN or the function code.
Granting permissions
You can use a resource-based policy or an identity-based policy to grant access to your function. 
The scope of the permission depends on whether you apply the policy to a function or to one 
version of a function. For more information about function resource names in policies, see Fine-
tuning the Resources and Conditions sections of policies.
Using versions
295

AWS Lambda
Developer Guide
You can simplify the management of event sources and AWS Identity and Access Management 
(IAM) policies by using function aliases. For more information, see Create an alias for a Lambda 
function.
Granting permissions
296

AWS Lambda
Developer Guide
Using tags on Lambda functions
You can tag functions to organize and manage your resources. Tags are free-form key-value pairs 
associated with your resources that are supported across AWS services. For more information about 
use cases for tags, see Common tagging strategies in the Tagging AWS Resources and Tag Editor 
Guide.
Tags apply at the function level, not to versions or aliases. Tags are not part of the version-speciﬁc 
conﬁguration that AWS Lambda creates a snapshot of when you publish a version. You can use the 
Lambda API to view and update tags. You can also view and update tags while managing a speciﬁc 
function in the Lambda console.
Sections
• Permissions required for working with tags
• Using tags with the Lambda console
• Using tags with the AWS CLI
Permissions required for working with tags
To allow an AWS Identity and Access Management (IAM) identity (user, group, or role) to read or set 
tags on a resource, grant it the corresponding permissions:
• lambda:ListTags–When a resource has tags, grant this permission to anyone who needs to call
ListTags on it. For tagged functions, this permission is also necessary for GetFunction.
• lambda:TagResource–Grant this permission to anyone who needs to call TagResource or 
perform a tag on create.
Optionally, consider granting the lambda:UntagResource permission as well to allow
UntagResource calls to the resource.
For more information, see Identity-based IAM policies for Lambda.
Using tags with the Lambda console
You can use the Lambda console to create functions that have tags, add tags to existing functions, 
and ﬁlter functions by tags that you add.
Tags
297

AWS Lambda
Developer Guide
To add tags when you create a function
1.
Open the Functions page of the Lambda console.
2.
Choose Create function.
3.
Choose Author from scratch or Container image.
4.
Under Basic information, set up your function. For more information about conﬁguring 
functions, see Conﬁguring functions.
5.
Expand Advanced settings, and then select Enable tags.
6.
Choose Add new tag, and then enter a Key and an optional Value. To add more tags, repeat 
this step.
7.
Choose Create function.
To add tags to an existing function
1.
Open the Functions page of the Lambda console.
2.
Choose the name of a function.
3.
Choose Conﬁguration, and then choose Tags.
4.
Under Tags, choose Manage tags.
5.
Choose Add new tag, and then enter a Key and an optional Value. To add more tags, repeat 
this step.
6.
Choose Save.
To ﬁlter functions with tags
1.
Open the Functions page of the Lambda console.
2.
Choose the search box to see a list of function properties and tag keys.
3.
Choose a tag key to see a list of values that are in use in the current AWS Region.
4.
Select Use: "tag-name" to see all functions tagged with this key, or choose an Operator to 
further ﬁlter by value.
5.
Select your tag value to ﬁlter by a combination of tag key and value.
The search bar also supports searching for tag keys. Enter tag to see only a list of tag keys, or 
enter the name of a key to ﬁnd it in the list.
Using tags with the console
298

AWS Lambda
Developer Guide
Using tags with the AWS CLI
You can add and remove tags on existing Lambda resources, including functions, with the Lambda 
API. You can also add tags when creating a function, which allows you to keep a resource tagged 
through its entire lifecycle.
Updating tags with the Lambda tag APIs
You can add and remove tags for supported Lambda resources through the TagResource and
UntagResource API operations.
You can call these operations using the AWS CLI. To add tags to an existing resource, use the tag-
resource command. This example adds two tags, one with the key Department and one with the 
key CostCenter.
aws lambda tag-resource \
--resource arn:aws:lambda:us-east-2:123456789012:resource-type:my-resource \
--tags Department=Marketing,CostCenter=1234ABCD
To remove tags, use the untag-resource command. This example removes the tag with the key
Department.
aws lambda untag-resource --resource arn:aws:lambda:us-east-1:123456789012:resource-
type:resource-identifier \
--tag-keys Department
Adding tags when creating a function
To create a new Lambda function with tags, use the CreateFunction API operation. Specify the
Tags parameter. You can call this operation with the create-function CLI command and the 
--tags option. Before using the tags parameter with CreateFunction, ensure that your role 
has permission to tag resources alongside the usual permissions needed for this operation. For 
more information about permissions for tagging, see the section called “Permissions required for 
working with tags”. This example adds two tags, one with the key Department and one with the 
key CostCenter.
aws lambda create-function --function-name my-function
--handler index.js --runtime nodejs22.x \
--role arn:aws:iam::123456789012:role/lambda-role \
Using tags with the AWS CLI
299

AWS Lambda
Developer Guide
--tags Department=Marketing,CostCenter=1234ABCD
Viewing tags on a function
To view the tags that are applied to a speciﬁc Lambda resource, use the ListTags API operation. 
For more information, see ListTags.
You can call this operation with the list-tags AWS CLI command by providing an ARN (Amazon 
Resource Name).
aws lambda list-tags --resource arn:aws:lambda:us-east-1:123456789012:resource-
type:resource-identifier
You can view the tags that are applied to a speciﬁc resource with the GetFunction API operation. 
Comparable functionality is not available for other resource types.
You can call this operation with the get-function CLI command:
aws lambda get-function --function-name my-function
Filtering resources by tag
You can use the AWS Resource Groups Tagging API GetResources API operation to ﬁlter your 
resources by tags. The GetResources operation receives up to 10 ﬁlters, with each ﬁlter 
containing a tag key and up to 10 tag values. You provide GetResources with a ResourceType
to ﬁlter by speciﬁc resource types.
You can call this operation using the get-resources AWS CLI command. For examples of using
get-resources, see get-resources in the AWS CLI Command Reference.
Using tags with the AWS CLI
300

AWS Lambda
Developer Guide
Response streaming for Lambda functions
You can conﬁgure your Lambda function URLs to stream response payloads back to clients. 
Response streaming can beneﬁt latency sensitive applications by improving time to ﬁrst byte 
(TTFB) performance. This is because you can send partial responses back to the client as they 
become available. Additionally, you can use response streaming to build functions that return 
larger payloads. Response stream payloads have a soft limit of 20 MB as compared to the 6 MB 
limit for buﬀered responses. Streaming a response also means that your function doesn’t need to 
ﬁt the entire response in memory. For very large responses, this can reduce the amount of memory 
you need to conﬁgure for your function.
The speed at which Lambda streams your responses depends on the response size. The streaming 
rate for the ﬁrst 6MB of your function’s response is uncapped. For responses larger than 6MB, 
the remainder of the response is subject to a bandwidth cap. For more information on streaming 
bandwidth, see Bandwidth limits for response streaming.
Streaming responses incurs a cost. For more information, see AWS Lambda Pricing.
Lambda supports response streaming on Node.js managed runtimes. For other languages, you 
can use a custom runtime with a custom Runtime API integration to stream responses or use the
Lambda Web Adapter. You can stream responses through Lambda function URLs, the AWS SDK, or 
using the Lambda InvokeWithResponseStream API.
Note
When testing your function through the Lambda console, you'll always see responses as 
buﬀered.
Topics
• Bandwidth limits for response streaming
• VPC compatibility with response streaming
• Writing response streaming-enabled Lambda functions
• Invoking a response streaming enabled function using Lambda function URLs
• Tutorial: Creating a response streaming Lambda function with a function URL
Response streaming
301

AWS Lambda
Developer Guide
Bandwidth limits for response streaming
The ﬁrst 6MB of your function’s response payload has uncapped bandwidth. After this initial burst, 
Lambda streams your response at a maximum rate of 2MBps. If your function responses never 
exceed 6MB, then this bandwidth limit never applies.
Note
Bandwidth limits only apply to your function’s response payload, and not to network access 
by your function.
The rate of uncapped bandwidth varies depending on a number of factors, including your 
function’s processing speed. You can normally expect a rate higher than 2MBps for the ﬁrst 6MB of 
your function’s response. If your function is streaming a response to a destination outside of AWS, 
the streaming rate also depends on the speed of the external internet connection.
VPC compatibility with response streaming
When using Lambda functions in a VPC environment, there are important considerations for 
response streaming:
• Lambda function URLs do not support response streaming within a VPC environment.
• You can use response streaming within a VPC by invoking your Lambda function through the 
AWS SDK using the InvokeWithResponseStream API. This requires setting up the appropriate 
VPC endpoints for Lambda.
• For VPC environments, you'll need to create an interface VPC endpoint for Lambda to enable 
communication between your resources in the VPC and the Lambda service.
A typical architecture for response streaming in a VPC might include:
Client in VPC -> Interface VPC endpoint for Lambda -> Lambda function -> Response 
 streaming back through the same path
Writing response streaming-enabled Lambda functions
Writing the handler for response streaming functions is diﬀerent than typical handler patterns. 
When writing streaming functions, be sure to do the following:
Bandwidth limits for response streaming
302

AWS Lambda
Developer Guide
• Wrap your function with the awslambda.streamifyResponse() decorator that the native 
Node.js runtimes provide.
• End the stream gracefully to ensure that all data processing is complete.
Conﬁguring a handler function to stream responses
To indicate to the runtime that Lambda should stream your function's responses, you must wrap 
your function with the streamifyResponse() decorator. This tells the runtime to use the proper 
logic path for streaming responses and enables the function to stream responses.
The streamifyResponse() decorator accepts a function that accepts the following parameters:
• event – Provides information about the function URL's invocation event, such as the HTTP 
method, query parameters, and the request body.
• responseStream – Provides a writable stream.
• context – Provides methods and properties with information about the invocation, function, 
and execution environment.
The responseStream object is a Node.js writableStream. As with any such stream, you should 
use the pipeline() method.
Example response streaming-enabled handler
const pipeline = require("util").promisify(require("stream").pipeline);
const { Readable } = require('stream');
exports.echo = awslambda.streamifyResponse(async (event, responseStream, _context) => { 
  // As an example, convert event to a readable stream. 
  const requestStream = Readable.from(Buffer.from(JSON.stringify(event))); 
  await pipeline(requestStream, responseStream);
});
While responseStream oﬀers the write() method to write to the stream, we recommend that 
you use pipeline() wherever possible. Using pipeline() ensures that the writable stream is 
not overwhelmed by a faster readable stream.
Writing functions
303

AWS Lambda
Developer Guide
Ending the stream
Make sure that you properly end the stream before the handler returns. The pipeline() method 
handles this automatically.
For other use cases, call the responseStream.end() method to properly end a stream. This 
method signals that no more data should be written to the stream. This method isn't required if 
you write to the stream with pipeline() or pipe().
Example Example ending a stream with pipeline()
const pipeline = require("util").promisify(require("stream").pipeline);
exports.handler = awslambda.streamifyResponse(async (event, responseStream, _context) 
 => { 
  await pipeline(requestStream, responseStream);
});
Example Example ending a stream without pipeline()
exports.handler = awslambda.streamifyResponse(async (event, responseStream, _context) 
 => { 
  responseStream.write("Hello "); 
  responseStream.write("world "); 
  responseStream.write("from "); 
  responseStream.write("Lambda!"); 
  responseStream.end();
});
Invoking a response streaming enabled function using Lambda 
function URLs
Note
You must invoke your function using a function URL to stream the responses.
You can invoke response streaming enabled functions by changing the invoke mode of your 
function's URL. The invoke mode determines which API operation Lambda uses to invoke your 
function. The available invoke modes are:
Invoking functions
304

AWS Lambda
Developer Guide
• BUFFERED – This is the default option. Lambda invokes your function using the Invoke API 
operation. Invocation results are available when the payload is complete. The maximum payload 
size is 6 MB.
• RESPONSE_STREAM – Enables your function to stream payload results as they become available. 
Lambda invokes your function using the InvokeWithResponseStream API operation. The 
maximum response payload size is 20 MB. However, you can request a quota increase.
You can still invoke your function without response streaming by directly calling the Invoke API 
operation. However, Lambda streams all response payloads for invocations that come through the 
function's URL until you change the invoke mode to BUFFERED.
Console
To set the invoke mode of a function URL (console)
1.
Open the Functions page of the Lambda console.
2.
Choose the name of the function that you want to set the invoke mode for.
3.
Choose the Conﬁguration tab, and then choose Function URL.
4.
Choose Edit, then choose Additional settings.
5.
Under Invoke mode, choose your desired invoke mode.
6.
Choose Save.
AWS CLI
To set the invoke mode of a function's URL (AWS CLI)
aws lambda update-function-url-config \ 
  --function-name my-function \ 
  --invoke-mode RESPONSE_STREAM
AWS CloudFormation
To set the invoke mode of a function's URL (AWS CloudFormation)
MyFunctionUrl: 
  Type: AWS::Lambda::Url 
  Properties: 
    AuthType: AWS_IAM 
Invoking functions
305

AWS Lambda
Developer Guide
    InvokeMode: RESPONSE_STREAM
For more information about conﬁguring function URLs, see Lambda function URLs.
Tutorial: Creating a response streaming Lambda function with a 
function URL
In this tutorial, you create a Lambda function deﬁned as a .zip ﬁle archive with a function URL 
endpoint that returns a response stream. For more information about conﬁguring function URLs, 
see Function URLs.
Prerequisites
This tutorial assumes that you have some knowledge of basic Lambda operations and the Lambda 
console. If you haven't already, follow the instructions in Create a Lambda function with the 
console to create your ﬁrst Lambda function.
To complete the following steps, you need the AWS CLI version 2. Commands and the expected 
output are listed in separate blocks:
aws --version
You should see the following output:
aws-cli/2.13.27 Python/3.11.6 Linux/4.14.328-248.540.amzn2.x86_64 exe/x86_64.amzn.2
For long commands, an escape character (\) is used to split a command over multiple lines.
On Linux and macOS, use your preferred shell and package manager.
Note
In Windows, some Bash CLI commands that you commonly use with Lambda (such as
zip) are not supported by the operating system's built-in terminals. To get a Windows-
integrated version of Ubuntu and Bash, install the Windows Subsystem for Linux. Example 
CLI commands in this guide use Linux formatting. Commands which include inline JSON 
documents must be reformatted if you are using the Windows CLI.
Tutorial: Creating a response streaming function with a function URL
306

AWS Lambda
Developer Guide
Create an execution role
Create the execution role that gives your Lambda function permission to access AWS resources.
To create an execution role
1.
Open the Roles page of the AWS Identity and Access Management (IAM) console.
2.
Choose Create role.
3.
Create a role with the following properties:
• Trusted entity type – AWS service
• Use case – Lambda
• Permissions – AWSLambdaBasicExecutionRole
• Role name – response-streaming-role
The AWSLambdaBasicExecutionRole policy has the permissions that the function needs to write 
logs to Amazon CloudWatch Logs. After you create the role, note down the its Amazon Resource 
Name (ARN). You'll need it in the next step.
Create a response streaming function (AWS CLI)
Create a response streaming Lambda function with a function URL endpoint using the AWS 
Command Line Interface (AWS CLI).
To create a function that can stream responses
1.
Copy the following code example into a ﬁle named index.mjs.
import util from 'util';
import stream from 'stream';
const { Readable } = stream;
const pipeline = util.promisify(stream.pipeline);
/* global awslambda */
export const handler = awslambda.streamifyResponse(async (event, responseStream, 
 _context) => { 
  const requestStream = Readable.from(Buffer.from(JSON.stringify(event))); 
  await pipeline(requestStream, responseStream);
});
Tutorial: Creating a response streaming function with a function URL
307

AWS Lambda
Developer Guide
2.
Create a deployment package.
zip function.zip index.mjs
3.
Create a Lambda function with the create-function command. Replace the value of --
role with the role ARN from the previous step.
aws lambda create-function \ 
  --function-name my-streaming-function \ 
  --runtime nodejs16.x \ 
  --zip-file fileb://function.zip \ 
  --handler index.handler \ 
  --role arn:aws:iam::123456789012:role/response-streaming-role
To create a function URL
1.
Add a resource-based policy to your function to allow access to your function URL. Replace the 
value of --principal with your AWS account ID.
aws lambda add-permission \ 
  --function-name my-streaming-function \ 
  --action lambda:InvokeFunctionUrl \ 
  --statement-id 12345 \ 
  --principal 123456789012 \ 
  --function-url-auth-type AWS_IAM \ 
  --statement-id url
2.
Create a URL endpoint for the function with the create-function-url-config command.
aws lambda create-function-url-config \ 
  --function-name my-streaming-function \ 
  --auth-type AWS_IAM \ 
  --invoke-mode RESPONSE_STREAM 
Test the function URL endpoint
Test your integration by invoking your function. You can open your function's URL in a browser, or 
you can use curl.
Tutorial: Creating a response streaming function with a function URL
308

AWS Lambda
Developer Guide
curl --request GET "<function_url>" --user "<key:token>" --aws-sigv4 "aws:amz:us-
east-1:lambda" --no-buffer
Our function URL uses the IAM_AUTH authentication type. This means that you need to sign 
requests with both your AWS access key and secret key. In the previous command, replace
<key:token> with the AWS access key ID. Enter your AWS secret key when prompted. If you don't 
have your AWS secret key, you can use temporary AWS credentials instead.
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
Tutorial: Creating a response streaming function with a function URL
309