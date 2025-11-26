# Building Lambda functions with Node.js

AWS Lambda
Developer Guide
Building Lambda functions with Node.js
You can run JavaScript code with Node.js in AWS Lambda. Lambda provides runtimes for Node.js 
that run your code to process events. Your code runs in an environment that includes the AWS SDK 
for JavaScript, with credentials from an AWS Identity and Access Management (IAM) role that you 
manage. To learn more about the SDK versions included with the Node.js runtimes, see the section 
called “Runtime-included SDK versions”.
Lambda supports the following Node.js runtimes.
Name
Identiﬁer
Operating 
system
Deprecation 
date
Block 
function 
create
Block 
function 
update
Node.js 22
nodejs22. 
x
Amazon 
Linux 2023
Apr 30, 2027
Jun 1, 2027
Jul 1, 2027
Node.js 20
nodejs20. 
x
Amazon 
Linux 2023
Apr 30, 2026
Jun 1, 2026
Jul 1, 2026
Node.js 18
nodejs18. 
x
Amazon 
Linux 2
Sep 1, 2025
Oct 1, 2025
Nov 1, 2025
To create a Node.js function
1.
Open the Lambda console.
2.
Choose Create function.
3.
Conﬁgure the following settings:
• Function name: Enter a name for the function.
• Runtime: Choose Node.js 22.x.
4.
Choose Create function.
The console creates a Lambda function with a single source ﬁle named index.mjs. You can edit 
this ﬁle and add more ﬁles in the built-in code editor. In the DEPLOY section, choose Deploy to 
467

AWS Lambda
Developer Guide
update your function's code. Then, to run your code, choose Create test event in the TEST EVENTS
section.
The index.mjs ﬁle exports a function named handler that takes an event object and a context 
object. This is the handler function that Lambda calls when the function is invoked. The Node.js 
function runtime gets invocation events from Lambda and passes them to the handler. In the 
function conﬁguration, the handler value is index.handler.
When you save your function code, the Lambda console creates a .zip ﬁle archive deployment 
package. When you develop your function code outside of the console (using an IDE) you need to
create a deployment package to upload your code to the Lambda function.
The function runtime passes a context object to the handler, in addition to the invocation event. 
The context object contains additional information about the invocation, the function, and the 
execution environment. More information is available from environment variables.
Your Lambda function comes with a CloudWatch Logs log group. The function runtime sends 
details about each invocation to CloudWatch Logs. It relays any logs that your function outputs
during invocation. If your function returns an error, Lambda formats the error and returns it to the 
invoker.
Topics
• Node.js initialization
• Runtime-included SDK versions
• Using keep-alive for TCP connections
• CA certiﬁcate loading
• Deﬁne Lambda function handler in Node.js
• Deploy Node.js Lambda functions with .zip ﬁle archives
• Deploy Node.js Lambda functions with container images
• Working with layers for Node.js Lambda functions
• Using the Lambda context object to retrieve Node.js function information
• Log and monitor Node.js Lambda functions
• Instrumenting Node.js code in AWS Lambda
468

AWS Lambda
Developer Guide
Node.js initialization
Node.js has a unique event loop model that causes its initialization behavior to be diﬀerent from 
other runtimes. Speciﬁcally, Node.js uses a non-blocking I/O model that supports asynchronous 
operations. This model allows Node.js to perform eﬃciently for most workloads. For example, 
if a Node.js function makes a network call, that request may be designated as an asynchronous 
operation and placed into a callback queue. The function may continue to process other operations 
within the main call stack without getting blocked by waiting for the network call to return. Once 
the network call is completed, its callback is executed and then removed from the callback queue.
Some initialization tasks may run asynchronously. These asynchronous tasks are not guaranteed 
to complete execution prior to an invocation. For example, code that makes a network call to 
fetch a parameter from AWS Parameter Store may not be complete by the time Lambda executes 
the handler function. As a result, the variable may be null during an invocation. There can also 
be a delay between INIT and INVOKE which can trigger errors in time-sensitive operations. In 
particular, AWS service calls can rely on time-sensitive request signatures, resulting in service call 
failures if the call is not completed during the INIT phase.
To avoid this, we recommend deploying your code as an ECMAScript module (ES module), and 
using top-level await to ensure all initialization is completed during the function INIT phase. 
This ensures initialization tasks are completed before handler invocations, avoids delays between
INIT and INVOKE disrupting time-sensitive operations, and also maximizes the eﬀectiveness of
provisioned concurrency in reducing cold start latency. For more information and an example, see
Using Node.js ES modules and top-level await in AWS Lambda.
Designating a function handler as an ES module
By default, Lambda treats ﬁles with the .js suﬃx as CommonJS modules. Optionally, you 
can designate your code as an ES module. You can do this in two ways: specifying the type as
module in the function's package.json ﬁle, or by using the .mjs ﬁle name extension. In the ﬁrst 
approach, your function code treats all .js ﬁles as ES modules, while in the second scenario, only 
the ﬁle you specify with .mjs is an ES module. You can mix ES modules and CommonJS modules 
by naming them .mjs and .cjs respectively, as .mjs ﬁles are always ES modules and .cjs ﬁles 
are always CommonJS modules.
Lambda searches folders in the NODE_PATH environment variable when loading ES modules. You 
can load the AWS SDK that's included in the runtime using ES module import statements. You can 
also load ES modules from layers.
Node.js initialization
469

AWS Lambda
Developer Guide
ES module example
Example – ES module handler
const url = "https://aws.amazon.com/";
export const handler = async(event) => { 
    try { 
        const res = await fetch(url); 
        console.info("status", res.status); 
        return res.status; 
    } 
    catch (e) { 
        console.error(e); 
        return 500; 
    }
};
CommonJS module example
Example – CommonJS module handler
const https = require("https");
let url = "https://aws.amazon.com/";
exports.handler = async function (event) { 
  let statusCode; 
  await new Promise(function (resolve, reject) { 
    https.get(url, (res) => { 
        statusCode = res.statusCode; 
        resolve(statusCode); 
      }).on("error", (e) => { 
        reject(Error(e)); 
      }); 
  }); 
  console.log(statusCode); 
  return statusCode;
};
Designating a function handler as an ES module
470

AWS Lambda
Developer Guide
Runtime-included SDK versions
All supported Lambda Node.js runtimes include a speciﬁc minor version of the AWS SDK for 
JavaScript v3, not the latest version. The speciﬁc minor version that's included in the runtime 
depends on the runtime version and your AWS Region. To ﬁnd the speciﬁc version of the SDK 
included in the runtime that you're using, create a Lambda function with the following code.
Example index.mjs
import packageJson from '@aws-sdk/client-s3/package.json' with { type: 'json' };
export const handler = async () => ({ version: packageJson.version });
This returns a response in the following format:
{ 
  "version": "3.632.0"
}
For more information, see Using the SDK for JavaScript v3 in your handler.
Using keep-alive for TCP connections
The default Node.js HTTP/HTTPS agent creates a new TCP connection for every new request. To 
avoid the cost of establishing new connections, keep-alive is enabled by default in nodejs18.x
and later Lambda runtimes. Keep-alive can reduce request times for Lambda functions that make 
multiple API calls using the SDK.
To disable keep-alive, see Reusing connections with keep-alive in Node.js in the AWS SDK for 
JavaScript 3.x Developer Guide. For more information about using keep-alive, see HTTP keep-alive is 
on by default in modular AWS SDK for JavaScript on the AWS Developer Tools Blog.
CA certiﬁcate loading
For Node.js runtime versions up to Node.js 18, Lambda automatically loads Amazon-speciﬁc CA 
(certiﬁcate authority) certiﬁcates to make it easier for you to create functions that interact with 
other AWS services. For example, Lambda includes the Amazon RDS certiﬁcates necessary for 
Runtime-included SDK versions
471

AWS Lambda
Developer Guide
validating the server identity certiﬁcate installed on your Amazon RDS database. This behavior can 
have a performance impact during cold starts.
Starting with Node.js 20, Lambda no longer loads additional CA certiﬁcates by default. The 
Node.js 20 runtime contains a certiﬁcate ﬁle with all Amazon CA certiﬁcates located at /var/
runtime/ca-cert.pem. To restore the same behavior from Node.js 18 and earlier runtimes, set 
the NODE_EXTRA_CA_CERTS environment variable to /var/runtime/ca-cert.pem.
For optimal performance, we recommend bundling only the certiﬁcates that you need with your 
deployment package and loading them via the NODE_EXTRA_CA_CERTS environment variable. 
The certiﬁcates ﬁle should consist of one or more trusted root or intermediate CA certiﬁcates 
in PEM format. For example, for RDS, include the required certiﬁcates alongside your code as
certificates/rds.pem. Then, load the certiﬁcates by setting NODE_EXTRA_CA_CERTS to /
var/task/certificates/rds.pem.
CA certiﬁcate loading
472

AWS Lambda
Developer Guide
Deﬁne Lambda function handler in Node.js
The Lambda function handler is the method in your function code that processes events. When 
your function is invoked, Lambda runs the handler method. Your function runs until the handler 
returns a response, exits, or times out.
This page describes how to work with Lambda function handlers in Node.js, including options for 
project setup, naming conventions, and best practices. This page also includes an example of a 
Node.js Lambda function that takes in information about an order, produces a text ﬁle receipt, and 
puts this ﬁle in an Amazon Simple Storage Service (Amazon S3) bucket. For information about 
how to deploy your function after writing it, see the section called “Deploy .zip ﬁle archives” or the 
section called “Deploy container images”.
Topics
• Setting up your Node.js handler project
• Example Node.js Lambda function code
• Handler naming conventions
• Deﬁning and accessing the input event object
• Valid handler patterns for Node.js functions
• Using the SDK for JavaScript v3 in your handler
• Accessing environment variables
• Using global state
• Code best practices for Node.js Lambda functions
Setting up your Node.js handler project
There are multiple ways to initialize a Node.js Lambda project. For example, you can create 
a standard Node.js project using npm, create an AWS SAM application, or create an AWS CDK 
application.
To create the project using npm:
npm init
This command initializes your project and generates a package.json ﬁle that manages your 
project's metadata and dependencies.
Handler
473

AWS Lambda
Developer Guide
Your function code lives in a .js or .mjs JavaScript ﬁle. In the following example, we name this 
ﬁle index.mjs because it uses an ES module handler. Lambda supports both ES module and 
CommonJS handlers. For more information, see Designating a function handler as an ES module.
A typical Node.js Lambda function project follows this general structure:
/project-root 
  ### index.mjs — Contains main handler
  ### package.json — Project metadata and dependencies
  ### package-lock.json — Dependency lock file
  ### node_modules/ — Installed dependencies
Example Node.js Lambda function code
The following example Lambda function code takes in information about an order, produces a text 
ﬁle receipt, and puts this ﬁle in an Amazon S3 bucket.
Note
This example uses an ES module handler. Lambda supports both ES module and 
CommonJS handlers. For more information, see Designating a function handler as an ES 
module.
Example index.mjs Lambda function
import { S3Client, PutObjectCommand } from '@aws-sdk/client-s3';
// Initialize the S3 client outside the handler for reuse
const s3Client = new S3Client();
/** 
 * Lambda handler for processing orders and storing receipts in S3. 
 * @param {Object} event - Input event containing order details 
 * @param {string} event.order_id - The unique identifier for the order 
 * @param {number} event.amount - The order amount 
 * @param {string} event.item - The item purchased 
 * @returns {Promise<string>} Success message 
 */
export const handler = async(event) => { 
    try { 
Example function
474

AWS Lambda
Developer Guide
        // Access environment variables 
        const bucketName = process.env.RECEIPT_BUCKET; 
        if (!bucketName) { 
            throw new Error('RECEIPT_BUCKET environment variable is not set'); 
        } 
        // Create the receipt content and key destination 
        const receiptContent = `OrderID: ${event.order_id}\nAmount: $
${event.amount.toFixed(2)}\nItem: ${event.item}`; 
        const key = `receipts/${event.order_id}.txt`; 
        // Upload the receipt to S3 
        await uploadReceiptToS3(bucketName, key, receiptContent); 
        console.log(`Successfully processed order ${event.order_id} and stored receipt 
 in S3 bucket ${bucketName}`); 
        return 'Success'; 
    } catch (error) { 
        console.error(`Failed to process order: ${error.message}`); 
        throw error; 
    }
};
/** 
 * Helper function to upload receipt to S3 
 * @param {string} bucketName - The S3 bucket name 
 * @param {string} key - The S3 object key 
 * @param {string} receiptContent - The content to upload 
 * @returns {Promise<void>} 
 */
async function uploadReceiptToS3(bucketName, key, receiptContent) { 
    try { 
        const command = new PutObjectCommand({ 
            Bucket: bucketName, 
            Key: key, 
            Body: receiptContent 
        }); 
        await s3Client.send(command); 
    } catch (error) { 
        throw new Error(`Failed to upload receipt to S3: ${error.message}`); 
    }
}
Example function
475

AWS Lambda
Developer Guide
This index.mjs ﬁle contains the following sections of code:
• import block: Use this block to include libraries that your Lambda function requires, such as
AWS SDK clients.
• const s3Client declaration: This initializes an Amazon S3 client outside of the handler 
function. This causes Lambda to run this code during the initialization phase, and the client is 
preserved for reuse across multiple invocations.
• JSDoc comment block: Deﬁne the input and output types for your handler using JSDoc 
annotations.
• export const handler: This is the main handler function that Lambda invokes. When 
deploying your function, specify index.handler for the Handler property. The value of the
Handler property is the ﬁle name and the name of the exported handler method, separated by 
a dot.
• uploadReceiptToS3 function: This is a helper function that's referenced by the main handler 
function.
For this function to work properly, its  execution role must allow the s3:PutObject action. Also, 
ensure that you deﬁne the RECEIPT_BUCKET environment variable. After a successful invocation, 
the Amazon S3 bucket should contain a receipt ﬁle.
Handler naming conventions
When you conﬁgure a function, the value of the Handler setting is the ﬁle name and the name of 
the exported handler method, separated by a dot. The default for functions created in the console 
and for examples in this guide is index.handler. This indicates the handler method that's 
exported from the index.js or index.mjs ﬁle.
If you create a function in the console using a diﬀerent ﬁle name or function handler name, you 
must edit the default handler name.
To change the function handler name (console)
1.
Open the Functions page of the Lambda console and choose your function.
2.
Choose the Code tab.
3.
Scroll down to the Runtime settings pane and choose Edit.
4.
In Handler, enter the new name for your function handler.
Handler naming conventions
476

AWS Lambda
Developer Guide
5.
Choose Save.
Deﬁning and accessing the input event object
JSON is the most common and standard input format for Lambda functions. In this example, the 
function expects an input similar to the following:
{ 
    "order_id": "12345", 
    "amount": 199.99, 
    "item": "Wireless Headphones"
}
When working with Lambda functions in Node.js, you can deﬁne the expected shape of the input 
event using JSDoc annotations. In this example, we deﬁne the input structure in the handler's 
JSDoc comment:
/** 
 * Lambda handler for processing orders and storing receipts in S3. 
 * @param {Object} event - Input event containing order details 
 * @param {string} event.order_id - The unique identifier for the order 
 * @param {number} event.amount - The order amount 
 * @param {string} event.item - The item purchased 
 * @returns {Promise<string>} Success message 
 */
After you deﬁne these types in your JSDoc comment, you can access the ﬁelds of the event object 
directly in your code. For example, event.order_id retrieves the value of order_id from the 
original input.
Valid handler patterns for Node.js functions
We recommend that you use async/await to declare the function handler instead of using
callbacks. Async/await is a concise and readable way to write asynchronous code, without the need 
for nested callbacks or chaining promises. With async/await, you can write code that reads like 
synchronous code, while still being asynchronous and non-blocking.
Input event object
477

AWS Lambda
Developer Guide
Using async/await (recommended)
The async keyword marks a function as asynchronous, and the await keyword pauses the 
execution of the function until a Promise is resolved. The handler accepts the following 
arguments:
• event: Contains the input data passed to your function.
• context: Contains information about the invocation, function, and execution environment. For 
more information, see Using the Lambda context object to retrieve Node.js function information.
Here are the valid signatures for the async/await pattern:
•
export const handler = async (event) => { };
•
export const handler = async (event, context) => { };
Note
Use a local integrated development environment (IDE) or text editor to write your 
TypeScript function code. You can’t create TypeScript code on the Lambda console.
Using callbacks
Callback handlers must use the event, context, and callback arguments. Example:
export const handler = (event, context, callback) => { };
The callback function expects an Error and a response, which must be JSON-serializable. The 
function continues to execute until the event loop is empty or the function times out. The response 
isn't sent to the invoker until all event loop tasks are ﬁnished. If the function times out, an error 
is returned instead. You can conﬁgure the runtime to send the response immediately by setting
context.callbackWaitsForEmptyEventLoop to false.
Example – HTTP request with callback
The following example function checks a URL and returns the status code to the invoker.
Valid handler patterns
478

AWS Lambda
Developer Guide
import https from "https";
let url = "https://aws.amazon.com/";
export const handler = (event, context, callback) => { 
  https.get(url, (res) => { 
    callback(null, res.statusCode); 
  }).on("error", (e) => { 
    callback(Error(e)); 
  });
};
Using the SDK for JavaScript v3 in your handler
Often, you’ll use Lambda functions to interact with or make updates to other AWS resources. 
The simplest way to interface with these resources is to use the AWS SDK for JavaScript. All
supported Lambda Node.js runtimes include the SDK for JavaScript version 3. However, we strongly 
recommend that you include the AWS SDK clients that you need in your deployment package. 
This maximizes backward compatibility during future Lambda runtime updates. Only rely on the 
runtime-provided SDK when you can't include additional packages (for example, when using the 
Lambda console code editor or inline code in an AWS CloudFormation template).
To add SDK dependencies to your function, use the npm install command for the speciﬁc SDK 
clients that you need. In the example code, we used the Amazon S3 client. Add this dependency by 
running the following command in the directory that contains your package.json ﬁle:
npm install @aws-sdk/client-s3
In the function code, import the client and commands that you need, as the example function 
demonstrates:
import { S3Client, PutObjectCommand } from '@aws-sdk/client-s3';
Then, initialize an Amazon S3 client:
const s3Client = new S3Client();
In this example, we initialized our Amazon S3 client outside of the main handler function to avoid 
having to initialize it every time we invoke our function. After you initialize your SDK client, you 
Using the SDK for JavaScript
479

AWS Lambda
Developer Guide
can then use it to make API calls for that AWS service. The example code calls the Amazon S3
PutObject API action as follows:
const command = new PutObjectCommand({ 
    Bucket: bucketName, 
    Key: key, 
    Body: receiptContent
});
Accessing environment variables
In your handler code, you can reference any environment variables by using process.env. In this 
example, we reference the deﬁned RECEIPT_BUCKET environment variable using the following 
lines of code:
// Access environment variables
const bucketName = process.env.RECEIPT_BUCKET;
if (!bucketName) { 
    throw new Error('RECEIPT_BUCKET environment variable is not set');
}
Using global state
Lambda runs your static code during the initialization phase before invoking your function for the 
ﬁrst time. Resources created during initialization stay in memory between invocations, so you can 
avoid having to create them every time you invoke your function.
In the example code, the S3 client initialization code is outside the handler. The runtime initializes 
the client before the function handles its ﬁrst event, and the client remains available for reuse 
across all invocations.
Code best practices for Node.js Lambda functions
Follow these guidelines when building Lambda functions:
• Separate the Lambda handler from your core logic. This allows you to make a more unit-
testable function.
• Control the dependencies in your function's deployment package.  The AWS Lambda 
execution environment contains a number of libraries. For the Node.js and Python runtimes, 
Accessing environment variables
480

AWS Lambda
Developer Guide
these include the AWS SDKs. To enable the latest set of features and security updates, Lambda 
will periodically update these libraries. These updates may introduce subtle changes to the 
behavior of your Lambda function. To have full control of the dependencies your function uses, 
package all of your dependencies with your deployment package.
• Minimize the complexity of your dependencies. Prefer simpler frameworks that load quickly on
execution environment startup.
• Minimize your deployment package size to its runtime necessities.  This will reduce the 
amount of time that it takes for your deployment package to be downloaded and unpacked 
ahead of invocation.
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
function invocations and escalated costs. If you see an unintended volume of invocations, set the 
function reserved concurrency to 0 immediately to throttle all invocations to the function, while 
you update the code.
• Do not use non-documented, non-public APIs in your Lambda function code. For AWS Lambda 
managed runtimes, Lambda periodically applies security and functional updates to Lambda's 
internal APIs. These internal API updates may be backwards-incompatible, leading to unintended 
Best practices
481

AWS Lambda
Developer Guide
consequences such as invocation failures if your function has a dependency on these non-public 
APIs. See the API reference for a list of publicly available APIs.
• Write idempotent code. Writing idempotent code for your functions ensures that duplicate 
events are handled the same way. Your code should properly validate events and gracefully 
handle duplicate events. For more information, see How do I make my Lambda function 
idempotent?.
Best practices
482

AWS Lambda
Developer Guide
Deploy Node.js Lambda functions with .zip ﬁle archives
Your AWS Lambda function’s code comprises a .js or .mjs ﬁle containing your function’s handler 
code, together with any additional packages and modules your code depends on. To deploy this 
function code to Lambda, you use a deployment package. This package may either be a .zip ﬁle 
archive or a container image. For more information about using container images with Node.js, see
Deploy Node.js Lambda functions with container images.
To create your deployment package as .zip ﬁle archive, you can use your command-line tool’s 
built-in .zip ﬁle archive utility, or any other .zip ﬁle utility such as 7zip. The examples shown in the 
following sections assume you’re using a command-line zip tool in a Linux or MacOS environment. 
To use the same commands in Windows, you can install the Windows Subsystem for Linux to get a 
Windows-integrated version of Ubuntu and Bash.
Note that Lambda uses POSIX ﬁle permissions, so you may need to set permissions for the 
deployment package folder before you create the .zip ﬁle archive.
Topics
• Runtime dependencies in Node.js
• Creating a .zip deployment package with no dependencies
• Creating a .zip deployment package with dependencies
• Creating a Node.js layer for your dependencies
• Dependency search path and runtime-included libraries
• Creating and updating Node.js Lambda functions using .zip ﬁles
Runtime dependencies in Node.js
For Lambda functions that use the Node.js runtime, a dependency can be any Node.js module. The 
Node.js runtime includes a number of common libraries, as well as a version of the AWS SDK for 
JavaScript. The nodejs16.x Lambda runtime includes version 2.x of the SDK. Runtime versions
nodejs18.x and later include version 3 of the SDK. To use version 2 of the SDK with runtime 
versions nodejs18.x and later, add the SDK to your .zip ﬁle deployment package. If your chosen 
runtime includes the version of the SDK you are using, you don't need to include the SDK library in 
your .zip ﬁle. To ﬁnd out which version of the SDK is included in the runtime you're using, see the 
section called “Runtime-included SDK versions”.
Deploy .zip ﬁle archives
483

AWS Lambda
Developer Guide
Lambda periodically updates the SDK libraries in the Node.js runtime to include the latest features 
and security upgrades. Lambda also applies security patches and updates to the other libraries 
included in the runtime. To have full control of the dependencies in your package, you can add your 
preferred version of any runtime-included dependency to your deployment package. For example, 
if you want to use a particular version of the SDK for JavaScript, you can include it in your .zip ﬁle 
as a dependency. For more information on adding runtime-included dependencies to your .zip ﬁle, 
see Dependency search path and runtime-included libraries.
Under the AWS shared responsibility model, you are responsible for the management of any 
dependencies in your functions' deployment packages. This includes applying updates and security 
patches. To update dependencies in your function's deployment package, ﬁrst create a new .zip 
ﬁle and then upload it to Lambda. See Creating a .zip deployment package with dependencies and
Creating and updating Node.js Lambda functions using .zip ﬁles for more information.
Creating a .zip deployment package with no dependencies
If your function code has no dependencies except for libraries included in the Lambda runtime, 
your .zip ﬁle contains only the index.js or index.mjs ﬁle with your function’s handler code. Use 
your preferred zip utility to create a .zip ﬁle with your index.js or index.mjs ﬁle at the root. If 
the ﬁle containing your handler code isn't at the root of your .zip ﬁle, Lambda won’t be able to run 
your code.
To learn how to deploy your .zip ﬁle to create a new Lambda function or update an existing one, 
see Creating and updating Node.js Lambda functions using .zip ﬁles.
Creating a .zip deployment package with dependencies
If your function code depends on packages or modules that aren't included in the Lambda Node.js 
runtime, you can either add these dependencies to your .zip ﬁle with your function code or use 
a Lambda layer. The instructions in this section show you how to include your dependencies in 
your .zip deployment package. For instructions on how to include your dependencies in a layer, see
the section called “Creating a Node.js layer for your dependencies”.
The following example CLI commands create a .zip ﬁle named my_deployment_package.zip
containing the index.js or index.mjs ﬁle with your function's handler code and its 
dependencies. In the example, you install dependencies using the npm package manager.
Creating a .zip deployment package with no dependencies
484

AWS Lambda
Developer Guide
To create the deployment package
1.
Navigate to the project directory containing your index.js or index.mjs source code ﬁle. In 
this example, the directory is named my_function.
cd my_function
2.
Install your function's required libraries in the node_modules directory using the npm 
install command. In this example you install the AWS X-Ray SDK for Node.js.
npm install aws-xray-sdk
This creates a folder structure similar to the following:
~/my_function
### index.mjs
### node_modules 
    ### async 
    ### async-listener 
    ### atomic-batcher 
    ### aws-sdk 
    ### aws-xray-sdk 
    ### aws-xray-sdk-core
You can also add custom modules that you create yourself to your deployment package. 
Create a directory under node_modules with the name of your module and save your custom 
written packages there.
3.
Create a .zip ﬁle that contains the contents of your project folder at the root. Use the r
(recursive) option to ensure that zip compresses the subfolders.
zip -r my_deployment_package.zip .
Creating a Node.js layer for your dependencies
The instructions in this section show you how to include your dependencies in a layer. For 
instructions on how to include your dependencies in your deployment package, see the section 
called “Creating a .zip deployment package with dependencies”.
Creating a Node.js layer for your dependencies
485

AWS Lambda
Developer Guide
When you add a layer to a function, Lambda loads the layer content into the /opt directory of 
that execution environment. For each Lambda runtime, the PATH variable already includes speciﬁc 
folder paths within the /opt directory. To ensure that Lambda picks up your layer content, your 
layer .zip ﬁle should have its dependencies in one of the following folder paths:
• nodejs/node_modules
• nodejs/node18/node_modules (NODE_PATH)
• nodejs/node20/node_modules (NODE_PATH)
• nodejs/node22/node_modules (NODE_PATH)
For example, your layer .zip ﬁle structure might look like the following:
xray-sdk.zip
# nodejs/node_modules/aws-xray-sdk
In addition, Lambda automatically detects any libraries in the /opt/lib directory, and any binaries 
in the /opt/bin directory. To ensure that Lambda properly ﬁnds your layer content, you can also 
create a layer with the following structure:
custom-layer.zip
# lib 
    | lib_1 
    | lib_2
# bin 
    | bin_1 
    | bin_2
After you package your layer, see the section called “Creating and deleting layers” and the section 
called “Adding layers” to complete your layer setup.
Dependency search path and runtime-included libraries
The Node.js runtime includes a number of common libraries, as well as a version of the AWS SDK 
for JavaScript. If you want to use a diﬀerent version of a runtime-included library, you can do this 
by bundling it with your function or by adding it as a dependency in your deployment package. For 
example, you can use a diﬀerent version of the SDK by adding it to your .zip deployment package. 
You can also include it in a Lambda layer for your function.
Dependency search path and runtime-included libraries
486

AWS Lambda
Developer Guide
When you use an import or require statement in your code, the Node.js runtime searches the 
directories in the NODE_PATH path until it ﬁnds the module. By default, the ﬁrst location the 
runtime searches is the directory into which your .zip deployment package is decompressed and 
mounted (/var/task). If you include a version of a runtime-included library in your deployment 
package, this version will take precedence over the version included in the runtime. Dependencies 
in your deployment package also have precedence over dependencies in layers.
When you add a dependency to a layer, Lambda extracts this to /opt/nodejs/nodexx/
node_modules where nodexx represents the version of the runtime you are using. In the search 
path, this directory has precedence over the directory containing the runtime-included libraries 
(/var/lang/lib/node_modules). Libraries in function layers therefore have precedence over 
versions included in the runtime.
You can see the full search path for your Lambda function by adding the following line of code.
console.log(process.env.NODE_PATH)
You can also add dependencies in a separate folder inside your .zip package. For example, you 
might add a custom module to a folder in your .zip package called common. When your .zip 
package is decompressed and mounted, this folder is placed inside the /var/task directory. To 
use a dependency from a folder in your .zip deployment package in your code, use an import { } 
from or const { } = require() statement, depending on whether you are using CJS or ESM 
module resolution. For example:
import { myModule } from './common'
If you bundle your code with esbuild, rollup, or similar, the dependencies used by your function 
are bundled together in one or more ﬁles. We recommend using this method to vend dependencies 
whenever possible. Compared to adding dependencies to your deployment package, bundling your 
code results in improved performance due to the reduction in I/O operations.
Creating and updating Node.js Lambda functions using .zip ﬁles
After you have created your .zip deployment package, you can use it to create a new Lambda 
function or update an existing one. You can deploy your .zip package using the Lambda console, 
the AWS Command Line Interface, and the Lambda API. You can also create and update Lambda 
functions using AWS Serverless Application Model (AWS SAM) and AWS CloudFormation.
Creating and updating Node.js Lambda functions using .zip ﬁles
487

AWS Lambda
Developer Guide
The maximum size for a .zip deployment package for Lambda is 250 MB (unzipped). Note that this 
limit applies to the combined size of all the ﬁles you upload, including any Lambda layers.
The Lambda runtime needs permission to read the ﬁles in your deployment package. In Linux 
permissions octal notation, Lambda needs 644 permissions for non-executable ﬁles (rw-r--r--) and 
755 permissions (rwxr-xr-x) for directories and executable ﬁles.
In Linux and MacOS, use the chmod command to change ﬁle permissions on ﬁles and directories in 
your deployment package. For example, to give a non-executable ﬁle the correct permissions, run 
the following command.
chmod 644 <filepath>
To change ﬁle permissions in Windows, see Set, View, Change, or Remove Permissions on an Object
in the Microsoft Windows documentation.
Note
If you don't grant Lambda the permissions it needs to access directories in your deployment 
package, Lambda sets the permissions for those directories to 755 (rwxr-xr-x).
Creating and updating functions with .zip ﬁles using the console
To create a new function, you must ﬁrst create the function in the console, then upload your .zip 
archive. To update an existing function, open the page for your function, then follow the same 
procedure to add your updated .zip ﬁle.
If your .zip ﬁle is less than 50MB, you can create or update a function by uploading the ﬁle directly 
from your local machine. For .zip ﬁles greater than 50MB, you must upload your package to an 
Amazon S3 bucket ﬁrst. For instructions on how to upload a ﬁle to an Amazon S3 bucket using the 
AWS Management Console, see Getting started with Amazon S3. To upload ﬁles using the AWS CLI, 
see Move objects in the AWS CLI User Guide.
Note
You cannot change the deployment package type (.zip or container image) for an existing 
function. For example, you cannot convert a container image function to use a .zip ﬁle 
archive. You must create a new function.
Creating and updating Node.js Lambda functions using .zip ﬁles
488

AWS Lambda
Developer Guide
To create a new function (console)
1.
Open the Functions page of the Lambda console and choose Create Function.
2.
Choose Author from scratch.
3.
Under Basic information, do the following:
a.
For Function name, enter the name for your function.
b.
For Runtime, select the runtime you want to use.
c.
(Optional) For Architecture, choose the instruction set architecture for your function. The 
default architecture is x86_64. Ensure that the .zip deployment package for your function 
is compatible with the instruction set architecture you select.
4.
(Optional) Under Permissions, expand Change default execution role. You can create a new
Execution role or use an existing one.
5.
Choose Create function. Lambda creates a basic 'Hello world' function using your chosen 
runtime.
To upload a .zip archive from your local machine (console)
1.
In the Functions page of the Lambda console, choose the function you want to upload the .zip 
ﬁle for.
2.
Select the Code tab.
3.
In the Code source pane, choose Upload from.
4.
Choose .zip ﬁle.
5.
To upload the .zip ﬁle, do the following:
a.
Select Upload, then select your .zip ﬁle in the ﬁle chooser.
b.
Choose Open.
c.
Choose Save.
To upload a .zip archive from an Amazon S3 bucket (console)
1.
In the Functions page of the Lambda console, choose the function you want to upload a 
new .zip ﬁle for.
2.
Select the Code tab.
3.
In the Code source pane, choose Upload from.
Creating and updating Node.js Lambda functions using .zip ﬁles
489

AWS Lambda
Developer Guide
4.
Choose Amazon S3 location.
5.
Paste the Amazon S3 link URL of your .zip ﬁle and choose Save.
Updating .zip ﬁle functions using the console code editor
For some functions with .zip deployment packages, you can use the Lambda console’s built-in 
code editor to update your function code directly. To use this feature, your function must meet the 
following criteria:
• Your function must use one of the interpreted language runtimes (Python, Node.js, or Ruby)
• Your function’s deployment package must be smaller than 50 MB (unzipped).
Function code for functions with container image deployment packages cannot be edited directly 
in the console.
To update function code using the console code editor
1.
Open the Functions page of the Lambda console and select your function.
2.
Select the Code tab.
3.
In the Code source pane, select your source code ﬁle and edit it in the integrated code editor.
4.
In the DEPLOY section, choose Deploy to update your function's code:
Creating and updating functions with .zip ﬁles using the AWS CLI
You can can use the AWS CLI to create a new function or to update an existing one using a .zip 
ﬁle. Use the create-function and update-function-code commands to deploy your .zip package. 
If your .zip ﬁle is smaller than 50MB, you can upload the .zip package from a ﬁle location on your 
local build machine. For larger ﬁles, you must upload your .zip package from an Amazon S3 bucket. 
For instructions on how to upload a ﬁle to an Amazon S3 bucket using the AWS CLI, see Move 
objects in the AWS CLI User Guide.
Creating and updating Node.js Lambda functions using .zip ﬁles
490

AWS Lambda
Developer Guide
Note
If you upload your .zip ﬁle from an Amazon S3 bucket using the AWS CLI, the bucket must 
be located in the same AWS Region as your function.
To create a new function using a .zip ﬁle with the AWS CLI, you must specify the following:
• The name of your function (--function-name)
• Your function’s runtime (--runtime)
• The Amazon Resource Name (ARN) of your function’s execution role (--role)
• The name of the handler method in your function code (--handler)
You must also specify the location of your .zip ﬁle. If your .zip ﬁle is located in a folder on your 
local build machine, use the --zip-file option to specify the ﬁle path, as shown in the following 
example command.
aws lambda create-function --function-name myFunction \
--runtime nodejs22.x --handler index.handler \
--role arn:aws:iam::111122223333:role/service-role/my-lambda-role \
--zip-file fileb://myFunction.zip
To specify the location of .zip ﬁle in an Amazon S3 bucket, use the --code option as shown in 
the following example command. You only need to use the S3ObjectVersion parameter for 
versioned objects.
aws lambda create-function --function-name myFunction \
--runtime nodejs22.x --handler index.handler \
--role arn:aws:iam::111122223333:role/service-role/my-lambda-role \
--code S3Bucket=amzn-s3-demo-
bucket,S3Key=myFileName.zip,S3ObjectVersion=myObjectVersion
To update an existing function using the CLI, you specify the the name of your function using the
--function-name parameter. You must also specify the location of the .zip ﬁle you want to use 
to update your function code. If your .zip ﬁle is located in a folder on your local build machine, use 
the --zip-file option to specify the ﬁle path, as shown in the following example command.
aws lambda update-function-code --function-name myFunction \
Creating and updating Node.js Lambda functions using .zip ﬁles
491

AWS Lambda
Developer Guide
--zip-file fileb://myFunction.zip
To specify the location of .zip ﬁle in an Amazon S3 bucket, use the --s3-bucket and --s3-key
options as shown in the following example command. You only need to use the --s3-object-
version parameter for versioned objects.
aws lambda update-function-code --function-name myFunction \
--s3-bucket amzn-s3-demo-bucket --s3-key myFileName.zip --s3-object-version myObject 
 Version
Creating and updating functions with .zip ﬁles using the Lambda API
To create and update functions using a .zip ﬁle archive, use the following API operations:
• CreateFunction
• UpdateFunctionCode
Creating and updating functions with .zip ﬁles using AWS SAM
The AWS Serverless Application Model (AWS SAM) is a toolkit that helps streamline the process of 
building and running serverless applications on AWS. You deﬁne the resources for your application 
in a YAML or JSON template and use the AWS SAM command line interface (AWS SAM CLI) to build, 
package, and deploy your applications. When you build a Lambda function from an AWS SAM 
template, AWS SAM automatically creates a .zip deployment package or container image with your 
function code and any dependencies you specify. To learn more about using AWS SAM to build 
and deploy Lambda functions, see Getting started with AWS SAM in the AWS Serverless Application 
Model Developer Guide.
You can also use AWS SAM to create a Lambda function using an existing .zip ﬁle archive. To create 
a Lambda function using AWS SAM, you can save your .zip ﬁle in an Amazon S3 bucket or in a local 
folder on your build machine. For instructions on how to upload a ﬁle to an Amazon S3 bucket 
using the AWS CLI, see Move objects in the AWS CLI User Guide.
In your AWS SAM template, the AWS::Serverless::Function resource speciﬁes your Lambda 
function. In this resource, set the following properties to create a function using a .zip ﬁle archive:
• PackageType - set to Zip
• CodeUri - set to the function code's Amazon S3 URI, path to local folder, or FunctionCode object
• Runtime - Set to your chosen runtime
Creating and updating Node.js Lambda functions using .zip ﬁles
492

AWS Lambda
Developer Guide
With AWS SAM, if your .zip ﬁle is larger than 50MB, you don’t need to upload it to an Amazon 
S3 bucket ﬁrst. AWS SAM can upload .zip packages up to the maximum allowed size of 250MB 
(unzipped) from a location on your local build machine.
To learn more about deploying functions using .zip ﬁle in AWS SAM, see AWS::Serverless::Function
in the AWS SAM Developer Guide.
Creating and updating functions with .zip ﬁles using AWS CloudFormation
You can use AWS CloudFormation to create a Lambda function using a .zip ﬁle archive. To create 
a Lambda function from a .zip ﬁle, you must ﬁrst upload your ﬁle to an Amazon S3 bucket. For 
instructions on how to upload a ﬁle to an Amazon S3 bucket using the AWS CLI, see Move objects
in the AWS CLI User Guide.
In your AWS CloudFormation template, the AWS::Lambda::Function resource speciﬁes your 
Lambda function. In this resource, set the following properties to create a function using a .zip ﬁle 
archive:
• PackageType - Set to Zip
• Code - Enter the Amazon S3 bucket name and the .zip ﬁle name in the S3Bucket and S3Key
ﬁelds
• Runtime - Set to your chosen runtime
The .zip ﬁle that AWS CloudFormation generates cannot exceed 4MB. To learn more about 
deploying functions using .zip ﬁle in AWS CloudFormation, see AWS::Lambda::Function in the AWS 
CloudFormation User Guide.
Creating and updating Node.js Lambda functions using .zip ﬁles
493

AWS Lambda
Developer Guide
Deploy Node.js Lambda functions with container images
There are three ways to build a container image for a Node.js Lambda function:
• Using an AWS base image for Node.js
The AWS base images are preloaded with a language runtime, a runtime interface client to 
manage the interaction between Lambda and your function code, and a runtime interface 
emulator for local testing.
• Using an AWS OS-only base image
AWS OS-only base images contain an Amazon Linux distribution and the runtime interface 
emulator. These images are commonly used to create container images for compiled languages, 
such as Go and Rust, and for a language or language version that Lambda doesn't provide a base 
image for, such as Node.js 19. You can also use OS-only base images to implement a custom 
runtime. To make the image compatible with Lambda, you must include the runtime interface 
client for Node.js in the image.
• Using a non-AWS base image
You can use an alternative base image from another container registry, such as Alpine Linux 
or Debian. You can also use a custom image created by your organization. To make the image 
compatible with Lambda, you must include the runtime interface client for Node.js in the image.
Tip
To reduce the time it takes for Lambda container functions to become active, see Use 
multi-stage builds in the Docker documentation. To build eﬃcient container images, follow 
the Best practices for writing Dockerﬁles.
This page explains how to build, test, and deploy container images for Lambda.
Topics
• AWS base images for Node.js
• Using an AWS base image for Node.js
• Using an alternative base image with the runtime interface client
Deploy container images
494

AWS Lambda
Developer Guide
AWS base images for Node.js
AWS provides the following base images for Node.js:
Tags
Runtime
Operating 
system
Dockerﬁle
Deprecation
22
Node.js 22
Amazon 
Linux 2023
Dockerﬁle for Node.js 22 
on GitHub
Apr 30, 2027
20
Node.js 20
Amazon 
Linux 2023
Dockerﬁle for Node.js 20 
on GitHub
Apr 30, 2026
18
Node.js 18
Amazon 
Linux 2
Dockerﬁle for Node.js 18 
on GitHub
Sep 1, 2025
Amazon ECR repository: gallery.ecr.aws/lambda/nodejs
The Node.js 20 and later base images are based on the Amazon Linux 2023 minimal container 
image. Earlier base images use Amazon Linux 2. AL2023 provides several advantages over Amazon 
Linux 2, including a smaller deployment footprint and updated versions of libraries such as glibc.
AL2023-based images use microdnf (symlinked as dnf) as the package manager instead 
of yum, which is the default package manager in Amazon Linux 2. microdnf is a standalone 
implementation of dnf. For a list of packages that are included in AL2023-based images, refer to 
the Minimal Container columns in Comparing packages installed on Amazon Linux 2023 Container 
Images. For more information about the diﬀerences between AL2023 and Amazon Linux 2, see
Introducing the Amazon Linux 2023 runtime for AWS Lambda on the AWS Compute Blog.
Note
To run AL2023-based images locally, including with AWS Serverless Application Model 
(AWS SAM), you must use Docker version 20.10.10 or later.
AWS base images for Node.js
495

AWS Lambda
Developer Guide
Using an AWS base image for Node.js
Prerequisites
To complete the steps in this section, you must have the following:
• AWS CLI version 2
• Docker (minimum version 25.0.0)
• The Docker buildx plugin.
• Node.js
Creating an image from a base image
To create a container image from an AWS base image for Node.js
1.
Create a directory for the project, and then switch to that directory.
mkdir example
cd example
2.
Create a new Node.js project with npm. To accept the default options provided in the 
interactive experience, press Enter.
npm init
3.
Create a new ﬁle called index.js. You can add the following sample function code to the ﬁle 
for testing, or use your own.
Example CommonJS handler
exports.handler = async (event) => { 
    const response = { 
        statusCode: 200, 
        body: JSON.stringify('Hello from Lambda!'), 
    }; 
    return response;
};
4.
If your function depends on libraries other than the AWS SDK for JavaScript, use npm to add 
them to your package.
Using an AWS base image
496

AWS Lambda
Developer Guide
5.
Create a new Dockerﬁle with the following conﬁguration:
• Set the FROM property to the URI of the base image.
• Use the COPY command to copy the function code and runtime dependencies to
{LAMBDA_TASK_ROOT}, a Lambda-deﬁned environment variable.
• Set the CMD argument to the Lambda function handler.
Note that the example Dockerﬁle does not include a USER instruction. When you deploy a 
container image to Lambda, Lambda automatically deﬁnes a default Linux user with least-
privileged permissions. This is diﬀerent from standard Docker behavior which defaults to the
root user when no USER instruction is provided.
Example Dockerﬁle
FROM public.ecr.aws/lambda/nodejs:22
# Copy function code
COPY index.js ${LAMBDA_TASK_ROOT} 
   
# Set the CMD to your handler (could also be done as a parameter override outside 
 of the Dockerfile)
CMD [ "index.handler" ]
6.
Build the Docker image with the docker build command. The following example names 
the image docker-image and gives it the test tag. To make your image compatible with 
Lambda, you must use the --provenance=false option.
docker buildx build --platform linux/amd64 --provenance=false -t docker-image:test
 .
Note
The command speciﬁes the --platform linux/amd64 option to ensure that your 
container is compatible with the Lambda execution environment regardless of the 
architecture of your build machine. If you intend to create a Lambda function using 
the ARM64 instruction set architecture, be sure to change the command to use the --
platform linux/arm64 option instead.
Using an AWS base image
497

AWS Lambda
Developer Guide
(Optional) Test the image locally
1.
Start the Docker image with the docker run command. In this example, docker-image is the 
image name and test is the tag.
docker run --platform linux/amd64 -p 9000:8080 docker-image:test
This command runs the image as a container and creates a local endpoint at
localhost:9000/2015-03-31/functions/function/invocations.
Note
If you built the Docker image for the ARM64 instruction set architecture, be sure to use 
the --platform linux/arm64 option instead of --platform linux/amd64.
2.
From a new terminal window, post an event to the local endpoint.
Linux/macOS
In Linux and macOS, run the following curl command:
curl "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{}'
This command invokes the function with an empty event and returns a response. If you're 
using your own function code rather than the sample function code, you might want to 
invoke the function with a JSON payload. Example:
curl "http://localhost:9000/2015-03-31/functions/function/invocations" -d 
 '{"payload":"hello world!"}'
PowerShell
In PowerShell, run the following Invoke-WebRequest command:
Invoke-WebRequest -Uri "http://localhost:9000/2015-03-31/functions/function/
invocations" -Method Post -Body '{}' -ContentType "application/json"
Using an AWS base image
498

AWS Lambda
Developer Guide
This command invokes the function with an empty event and returns a response. If you're 
using your own function code rather than the sample function code, you might want to 
invoke the function with a JSON payload. Example:
Invoke-WebRequest -Uri "http://localhost:9000/2015-03-31/functions/function/
invocations" -Method Post -Body '{"payload":"hello world!"}' -ContentType 
 "application/json"
3.
Get the container ID.
docker ps
4.
Use the docker kill command to stop the container. In this command, replace 3766c4ab331c
with the container ID from the previous step.
docker kill 3766c4ab331c
Deploying the image
To upload the image to Amazon ECR and create the Lambda function
1.
Run the get-login-password command to authenticate the Docker CLI to your Amazon ECR 
registry.
• Set the --region value to the AWS Region where you want to create the Amazon ECR 
repository.
• Replace 111122223333 with your AWS account ID.
aws ecr get-login-password --region us-east-1 | docker login --username AWS --
password-stdin 111122223333.dkr.ecr.us-east-1.amazonaws.com
2.
Create a repository in Amazon ECR using the create-repository command.
aws ecr create-repository --repository-name hello-world --region us-east-1 --image-
scanning-configuration scanOnPush=true --image-tag-mutability MUTABLE
Using an AWS base image
499

AWS Lambda
Developer Guide
Note
The Amazon ECR repository must be in the same AWS Region as the Lambda function.
If successful, you see a response like this:
{ 
    "repository": { 
        "repositoryArn": "arn:aws:ecr:us-east-1:111122223333:repository/hello-
world", 
        "registryId": "111122223333", 
        "repositoryName": "hello-world", 
        "repositoryUri": "111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-
world", 
        "createdAt": "2023-03-09T10:39:01+00:00", 
        "imageTagMutability": "MUTABLE", 
        "imageScanningConfiguration": { 
            "scanOnPush": true 
        }, 
        "encryptionConfiguration": { 
            "encryptionType": "AES256" 
        } 
    }
}
3.
Copy the repositoryUri from the output in the previous step.
4.
Run the docker tag command to tag your local image into your Amazon ECR repository as the 
latest version. In this command:
• docker-image:test is the name and tag of your Docker image. This is the image name 
and tag that you speciﬁed in the docker build command.
• Replace <ECRrepositoryUri> with the repositoryUri that you copied. Make sure to 
include :latest at the end of the URI.
docker tag docker-image:test <ECRrepositoryUri>:latest
Example:
Using an AWS base image
500

AWS Lambda
Developer Guide
docker tag docker-image:test 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-
world:latest
5.
Run the docker push command to deploy your local image to the Amazon ECR repository. 
Make sure to include :latest at the end of the repository URI.
docker push 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest
6.
Create an execution role for the function, if you don't already have one. You need the Amazon 
Resource Name (ARN) of the role in the next step.
7.
Create the Lambda function. For ImageUri, specify the repository URI from earlier. Make sure 
to include :latest at the end of the URI.
aws lambda create-function \ 
  --function-name hello-world \ 
  --package-type Image \ 
  --code ImageUri=111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest \ 
  --role arn:aws:iam::111122223333:role/lambda-ex
Note
You can create a function using an image in a diﬀerent AWS account, as long as the 
image is in the same Region as the Lambda function. For more information, see 
Amazon ECR cross-account permissions.
8.
Invoke the function.
aws lambda invoke --function-name hello-world response.json
You should see a response like this:
{ 
  "ExecutedVersion": "$LATEST",  
  "StatusCode": 200
}
9.
To see the output of the function, check the response.json ﬁle.
Using an AWS base image
501

AWS Lambda
Developer Guide
To update the function code, you must build the image again, upload the new image to the 
Amazon ECR repository, and then use the update-function-code command to deploy the image to 
the Lambda function.
Lambda resolves the image tag to a speciﬁc image digest. This means that if you point the 
image tag that was used to deploy the function to a new image in Amazon ECR, Lambda doesn't 
automatically update the function to use the new image.
To deploy the new image to the same Lambda function, you must use the update-function-code
command, even if the image tag in Amazon ECR remains the same. In the following example, the
--publish option creates a new version of the function using the updated container image.
aws lambda update-function-code \ 
  --function-name hello-world \ 
  --image-uri 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest \ 
  --publish
Using an alternative base image with the runtime interface client
If you use an OS-only base image or an alternative base image, you must include the runtime 
interface client in your image. The runtime interface client extends the Runtime API, which 
manages the interaction between Lambda and your function code.
Install the Node.js runtime interface client using the npm package manager:
npm install aws-lambda-ric
You can also download the Node.js runtime interface client from GitHub.
The following example demonstrates how to build a container image for Node.js using a non-
AWS base image. The example Dockerﬁle uses a buster base image. The Dockerﬁle includes the 
runtime interface client.
Prerequisites
To complete the steps in this section, you must have the following:
• AWS CLI version 2
• Docker (minimum version 25.0.0)
• The Docker buildx plugin.
Using a non-AWS base image
502

AWS Lambda
Developer Guide
• Node.js
Creating an image from an alternative base image
To create a container image from a non-AWS base image
1.
Create a directory for the project, and then switch to that directory.
mkdir example
cd example
2.
Create a new Node.js project with npm. To accept the default options provided in the 
interactive experience, press Enter.
npm init
3.
Create a new ﬁle called index.js. You can add the following sample function code to the ﬁle 
for testing, or use your own.
Example CommonJS handler
exports.handler = async (event) => { 
    const response = { 
        statusCode: 200, 
        body: JSON.stringify('Hello from Lambda!'), 
    }; 
    return response;
};
4.
Create a new Dockerﬁle. The following Dockerﬁle uses a buster base image instead of an
AWS base image. The Dockerﬁle includes the runtime interface client, which makes the image 
compatible with Lambda. The Dockerﬁle uses a multi-stage build. The ﬁrst stage creates a 
build image, which is a standard Node.js environment where the function's dependencies are 
installed. The second stage creates a slimmer image which includes the function code and its 
dependencies. This reduces the ﬁnal image size.
• Set the FROM property to the base image identiﬁer.
• Use the COPY command to copy the function code and runtime dependencies.
• Set the ENTRYPOINT to the module that you want the Docker container to run when it 
starts. In this case, the module is the runtime interface client.
Using a non-AWS base image
503

AWS Lambda
Developer Guide
• Set the CMD argument to the Lambda function handler.
Note that the example Dockerﬁle does not include a USER instruction. When you deploy a 
container image to Lambda, Lambda automatically deﬁnes a default Linux user with least-
privileged permissions. This is diﬀerent from standard Docker behavior which defaults to the
root user when no USER instruction is provided.
Example Dockerﬁle
# Define custom function directory
ARG FUNCTION_DIR="/function"
FROM node:20-buster as build-image
# Include global arg in this stage of the build
ARG FUNCTION_DIR
# Install build dependencies
RUN apt-get update && \ 
    apt-get install -y \ 
    g++ \ 
    make \ 
    cmake \ 
    unzip \ 
    libcurl4-openssl-dev
# Copy function code
RUN mkdir -p ${FUNCTION_DIR}
COPY . ${FUNCTION_DIR}
WORKDIR ${FUNCTION_DIR}
# Install Node.js dependencies
RUN npm install
# Install the runtime interface client
RUN npm install aws-lambda-ric
# Grab a fresh slim copy of the image to reduce the final size
FROM node:20-buster-slim
# Required for Node runtimes which use npm@8.6.0+ because
Using a non-AWS base image
504

AWS Lambda
Developer Guide
# by default npm writes logs under /home/.npm and Lambda fs is read-only
ENV NPM_CONFIG_CACHE=/tmp/.npm
# Include global arg in this stage of the build
ARG FUNCTION_DIR
# Set working directory to function root directory
WORKDIR ${FUNCTION_DIR}
# Copy in the built dependencies
COPY --from=build-image ${FUNCTION_DIR} ${FUNCTION_DIR}
# Set runtime interface client as default command for the container runtime
ENTRYPOINT ["/usr/local/bin/npx", "aws-lambda-ric"]
# Pass the name of the function handler as an argument to the runtime
CMD ["index.handler"]
5.
Build the Docker image with the docker build command. The following example names 
the image docker-image and gives it the test tag. To make your image compatible with 
Lambda, you must use the --provenance=false option.
docker buildx build --platform linux/amd64 --provenance=false -t docker-image:test
 .
Note
The command speciﬁes the --platform linux/amd64 option to ensure that your 
container is compatible with the Lambda execution environment regardless of the 
architecture of your build machine. If you intend to create a Lambda function using 
the ARM64 instruction set architecture, be sure to change the command to use the --
platform linux/arm64 option instead.
(Optional) Test the image locally
Use the runtime interface emulator to locally test the image. You can build the emulator into your 
image or use the following procedure to install it on your local machine.
Using a non-AWS base image
505

AWS Lambda
Developer Guide
To install and run the runtime interface emulator on your local machine
1.
From your project directory, run the following command to download the runtime interface 
emulator (x86-64 architecture) from GitHub and install it on your local machine.
Linux/macOS
mkdir -p ~/.aws-lambda-rie && \ 
    curl -Lo ~/.aws-lambda-rie/aws-lambda-rie https://github.com/aws/aws-lambda-
runtime-interface-emulator/releases/latest/download/aws-lambda-rie && \ 
    chmod +x ~/.aws-lambda-rie/aws-lambda-rie
To install the arm64 emulator, replace the GitHub repository URL in the previous command 
with the following:
https://github.com/aws/aws-lambda-runtime-interface-emulator/releases/latest/
download/aws-lambda-rie-arm64
PowerShell
$dirPath = "$HOME\.aws-lambda-rie"
if (-not (Test-Path $dirPath)) { 
    New-Item -Path $dirPath -ItemType Directory
} 
       
$downloadLink = "https://github.com/aws/aws-lambda-runtime-interface-emulator/
releases/latest/download/aws-lambda-rie"
$destinationPath = "$HOME\.aws-lambda-rie\aws-lambda-rie"
Invoke-WebRequest -Uri $downloadLink -OutFile $destinationPath
To install the arm64 emulator, replace the $downloadLink with the following:
https://github.com/aws/aws-lambda-runtime-interface-emulator/releases/latest/
download/aws-lambda-rie-arm64
2.
Start the Docker image with the docker run command. Note the following:
• docker-image is the image name and test is the tag.
• /usr/local/bin/npx aws-lambda-ric index.handler is the ENTRYPOINT followed 
by the CMD from your Dockerﬁle.
Using a non-AWS base image
506

AWS Lambda
Developer Guide
Linux/macOS
docker run --platform linux/amd64 -d -v ~/.aws-lambda-rie:/aws-lambda -p 
 9000:8080 \ 
    --entrypoint /aws-lambda/aws-lambda-rie \ 
     docker-image:test \ 
         /usr/local/bin/npx aws-lambda-ric index.handler
PowerShell
docker run --platform linux/amd64 -d -v "$HOME\.aws-lambda-rie:/aws-lambda" -p 
 9000:8080 `
--entrypoint /aws-lambda/aws-lambda-rie `
docker-image:test ` 
     /usr/local/bin/npx aws-lambda-ric index.handler
This command runs the image as a container and creates a local endpoint at
localhost:9000/2015-03-31/functions/function/invocations.
Note
If you built the Docker image for the ARM64 instruction set architecture, be sure to use 
the --platform linux/arm64 option instead of --platform linux/amd64.
3.
Post an event to the local endpoint.
Linux/macOS
In Linux and macOS, run the following curl command:
curl "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{}'
This command invokes the function with an empty event and returns a response. If you're 
using your own function code rather than the sample function code, you might want to 
invoke the function with a JSON payload. Example:
Using a non-AWS base image
507

AWS Lambda
Developer Guide
curl "http://localhost:9000/2015-03-31/functions/function/invocations" -d 
 '{"payload":"hello world!"}'
PowerShell
In PowerShell, run the following Invoke-WebRequest command:
Invoke-WebRequest -Uri "http://localhost:9000/2015-03-31/functions/function/
invocations" -Method Post -Body '{}' -ContentType "application/json"
This command invokes the function with an empty event and returns a response. If you're 
using your own function code rather than the sample function code, you might want to 
invoke the function with a JSON payload. Example:
Invoke-WebRequest -Uri "http://localhost:9000/2015-03-31/functions/function/
invocations" -Method Post -Body '{"payload":"hello world!"}' -ContentType 
 "application/json"
4.
Get the container ID.
docker ps
5.
Use the docker kill command to stop the container. In this command, replace 3766c4ab331c
with the container ID from the previous step.
docker kill 3766c4ab331c
Deploying the image
To upload the image to Amazon ECR and create the Lambda function
1.
Run the get-login-password command to authenticate the Docker CLI to your Amazon ECR 
registry.
• Set the --region value to the AWS Region where you want to create the Amazon ECR 
repository.
• Replace 111122223333 with your AWS account ID.
Using a non-AWS base image
508

AWS Lambda
Developer Guide
aws ecr get-login-password --region us-east-1 | docker login --username AWS --
password-stdin 111122223333.dkr.ecr.us-east-1.amazonaws.com
2.
Create a repository in Amazon ECR using the create-repository command.
aws ecr create-repository --repository-name hello-world --region us-east-1 --image-
scanning-configuration scanOnPush=true --image-tag-mutability MUTABLE
Note
The Amazon ECR repository must be in the same AWS Region as the Lambda function.
If successful, you see a response like this:
{ 
    "repository": { 
        "repositoryArn": "arn:aws:ecr:us-east-1:111122223333:repository/hello-
world", 
        "registryId": "111122223333", 
        "repositoryName": "hello-world", 
        "repositoryUri": "111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-
world", 
        "createdAt": "2023-03-09T10:39:01+00:00", 
        "imageTagMutability": "MUTABLE", 
        "imageScanningConfiguration": { 
            "scanOnPush": true 
        }, 
        "encryptionConfiguration": { 
            "encryptionType": "AES256" 
        } 
    }
}
3.
Copy the repositoryUri from the output in the previous step.
4.
Run the docker tag command to tag your local image into your Amazon ECR repository as the 
latest version. In this command:
Using a non-AWS base image
509

AWS Lambda
Developer Guide
• docker-image:test is the name and tag of your Docker image. This is the image name 
and tag that you speciﬁed in the docker build command.
• Replace <ECRrepositoryUri> with the repositoryUri that you copied. Make sure to 
include :latest at the end of the URI.
docker tag docker-image:test <ECRrepositoryUri>:latest
Example:
docker tag docker-image:test 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-
world:latest
5.
Run the docker push command to deploy your local image to the Amazon ECR repository. 
Make sure to include :latest at the end of the repository URI.
docker push 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest
6.
Create an execution role for the function, if you don't already have one. You need the Amazon 
Resource Name (ARN) of the role in the next step.
7.
Create the Lambda function. For ImageUri, specify the repository URI from earlier. Make sure 
to include :latest at the end of the URI.
aws lambda create-function \ 
  --function-name hello-world \ 
  --package-type Image \ 
  --code ImageUri=111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest \ 
  --role arn:aws:iam::111122223333:role/lambda-ex
Note
You can create a function using an image in a diﬀerent AWS account, as long as the 
image is in the same Region as the Lambda function. For more information, see 
Amazon ECR cross-account permissions.
8.
Invoke the function.
Using a non-AWS base image
510

AWS Lambda
Developer Guide
aws lambda invoke --function-name hello-world response.json
You should see a response like this:
{ 
  "ExecutedVersion": "$LATEST",  
  "StatusCode": 200
}
9.
To see the output of the function, check the response.json ﬁle.
To update the function code, you must build the image again, upload the new image to the 
Amazon ECR repository, and then use the update-function-code command to deploy the image to 
the Lambda function.
Lambda resolves the image tag to a speciﬁc image digest. This means that if you point the 
image tag that was used to deploy the function to a new image in Amazon ECR, Lambda doesn't 
automatically update the function to use the new image.
To deploy the new image to the same Lambda function, you must use the update-function-code
command, even if the image tag in Amazon ECR remains the same. In the following example, the
--publish option creates a new version of the function using the updated container image.
aws lambda update-function-code \ 
  --function-name hello-world \ 
  --image-uri 111122223333.dkr.ecr.us-east-1.amazonaws.com/hello-world:latest \ 
  --publish
Using a non-AWS base image
511

AWS Lambda
Developer Guide
Working with layers for Node.js Lambda functions
Use Lambda layers to package code and dependencies that you want to reuse across multiple 
functions. Layers usually contain library dependencies, a custom runtime, or conﬁguration ﬁles. 
Creating a layer involves three general steps:
1. Package your layer content. This means creating a .zip ﬁle archive that contains the 
dependencies you want to use in your functions.
2. Create the layer in Lambda.
3. Add the layer to your functions.
Topics
• Package your layer content
• Create the layer in Lambda
• Add the layer to your function
• Sample app
Package your layer content
To create a layer, bundle your packages into a .zip ﬁle archive that meets the following 
requirements:
• Build the layer using the same Node.js version that you plan to use for the Lambda function. For 
example, if you build your layer using Node.js 22, use the Node.js 22 runtime for your function.
• Your layer's .zip ﬁle must use one of these directory structures:
• nodejs/node_modules
• nodejs/nodeX/node_modules (where X is your Node.js version, for example node22)
For more information, see Layer paths for each Lambda runtime.
• The packages in your layer must be compatible with Linux. Lambda functions run on Amazon 
Linux.
• If your layer includes native binaries or executable ﬁles, they must target the same architecture
(x86_64 or arm64) as your function.
Layers
512

AWS Lambda
Developer Guide
You can create layers that contain either third-party Node.js libraries installed with npm (such as
axios or lodash) or your own JavaScript modules.
Third-party dependencies
To create a layer using npm packages
1.
Create the required directory structure and install packages directly into it:
mkdir -p nodejs
npm install --prefix nodejs lodash axios
This command installs the packages directly into the nodejs/node_modules directory, which 
is the structure that Lambda requires.
Note
For packages with native dependencies or binary components (such as sharp or
bcrypt), ensure that they're compatible with the Lambda Linux environment and your 
function's architecture. You might need to use the --platform ﬂag:
npm install --prefix nodejs --platform=linux --arch=x64 sharp
For more complex native dependencies, you might need to compile them in a Linux 
environment that matches the Lambda runtime. You can use Docker for this purpose.
2.
Zip the layer content:
Linux/macOS
zip -r layer.zip nodejs/
PowerShell
Compress-Archive -Path .\nodejs -DestinationPath .\layer.zip
The directory structure of your .zip ﬁle should look like this:
Package your layer content
513

AWS Lambda
Developer Guide
nodejs/               
### node_modules/ 
    ### lodash/ 
    ### axios/ 
    ### (dependencies of the other packages)
Note
Make sure your .zip ﬁle includes the nodejs directory at the root level with
node_modules inside it. This structure ensures that Lambda can locate and import 
your packages.
Custom JavaScript modules
To create a layer using your own code
1.
Create the required directory structure for your layer:
mkdir -p nodejs/node_modules/validator
2.
Create a package.json ﬁle for your custom module to deﬁne how it should be imported:
Example package.json
{ 
  "name": "validator", 
  "version": "1.0.0", 
  "type": "module", 
  "main": "index.mjs"
}
3.
Create your JavaScript module ﬁle:
Example nodejs/node_modules/validator/index.mjs
export function validateOrder(orderData) { 
  // Validates an order and returns formatted data 
  const requiredFields = ['productId', 'quantity']; 
   
Package your layer content
514

AWS Lambda
Developer Guide
  // Check required fields 
  const missingFields = requiredFields.filter(field => !(field in orderData)); 
  if (missingFields.length > 0) { 
    throw new Error(`Missing required fields: ${missingFields.join(', ')}`); 
  } 
   
  // Validate quantity 
  const quantity = orderData.quantity; 
  if (!Number.isInteger(quantity) || quantity < 1) { 
    throw new Error('Quantity must be a positive integer'); 
  } 
   
  // Format and return the validated data 
  return { 
    productId: String(orderData.productId), 
    quantity: quantity, 
    shippingPriority: orderData.priority || 'standard' 
  };
}
export function formatResponse(statusCode, body) { 
  // Formats the API response 
  return { 
    statusCode: statusCode, 
    body: JSON.stringify(body) 
  };
}
4.
Zip the layer content:
Linux/macOS
zip -r layer.zip nodejs/
PowerShell
Compress-Archive -Path .\nodejs -DestinationPath .\layer.zip
The directory structure of your .zip ﬁle should look like this:
nodejs/               
Package your layer content
515

AWS Lambda
Developer Guide
### node_modules/ 
    ### validator/ 
        ### package.json 
        ### index.mjs
5.
In your function, import and use the modules. Example:
import { validateOrder, formatResponse } from 'validator';
export const handler = async (event) => { 
  try { 
    // Parse the order data from the event body 
    const orderData = JSON.parse(event.body || '{}'); 
     
    // Validate and format the order 
    const validatedOrder = validateOrder(orderData); 
     
    return formatResponse(200, { 
      message: 'Order validated successfully', 
      order: validatedOrder 
    }); 
  } catch (error) { 
    if (error instanceof Error && error.message.includes('Missing required 
 fields')) { 
      return formatResponse(400, { 
        error: error.message 
      }); 
    } 
     
    return formatResponse(500, { 
      error: 'Internal server error' 
    }); 
  }
};
You can use the following test event to invoke the function:
{ 
    "body": "{\"productId\": \"ABC123\", \"quantity\": 2, \"priority\": \"express
\"}"
}
Package your layer content
516

AWS Lambda
Developer Guide
Expected response:
{ 
  "statusCode": 200, 
  "body": "{\"message\":\"Order validated successfully\",\"order\":{\"productId\":
\"ABC123\",\"quantity\":2,\"shippingPriority\":\"express\"}}"
}
Create the layer in Lambda
You can publish your layer using either the AWS CLI or the Lambda console.
AWS CLI
Run the publish-layer-version AWS CLI command to create the Lambda layer:
aws lambda publish-layer-version --layer-name my-layer --zip-file fileb://layer.zip 
 --compatible-runtimes nodejs22.x
The compatible runtimes parameter is optional. When speciﬁed, Lambda uses this parameter to 
ﬁlter layers in the Lambda console.
Console
To create a layer (console)
1.
Open the Layers page of the Lambda console.
2.
Choose Create layer.
3.
Choose Upload a .zip ﬁle, and then upload the .zip archive that you created earlier.
4.
(Optional) For Compatible runtimes, choose the Node.js runtime that corresponds to the 
Node.js version you used to build your layer.
5.
Choose Create.
Create the layer in Lambda
517

AWS Lambda
Developer Guide
Add the layer to your function
AWS CLI
To attach the layer to your function, run the update-function-conﬁguration AWS CLI command. 
For the --layers parameter, use the layer ARN. The ARN must specify the version (for 
example, arn:aws:lambda:us-east-1:123456789012:layer:my-layer:1). For more 
information, see Layers and layer versions.
aws lambda update-function-configuration --function-name my-function --cli-binary-
format raw-in-base64-out --layers "arn:aws:lambda:us-east-1:123456789012:layer:my-
layer:1"
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the 
default setting, run aws configure set cli-binary-format raw-in-base64-out. For 
more information, see AWS CLI supported global command line options in the AWS Command 
Line Interface User Guide for Version 2.
Console
To add a layer to a function
1.
Open the Functions page of the Lambda console.
2.
Choose the function.
3.
Scroll down to the Layers section, and then choose Add a layer.
4.
Under Choose a layer, select Custom layers, and then choose your layer.
Note
If you didn't add a compatible runtime when you created the layer, your layer won't 
be listed here. You can specify the layer ARN instead.
5.
Choose Add.
Sample app
For more examples of how to use Lambda layers, see the layer-nodejs sample application in the 
AWS Lambda Developer Guide GitHub repository. This application includes a layer that contains the
Add the layer to your function
518

AWS Lambda
Developer Guide
lodash library. After creating the layer, you can deploy and invoke the corresponding function to 
conﬁrm that the layer works as expected.
Sample app
519

AWS Lambda
Developer Guide
Using the Lambda context object to retrieve Node.js function 
information
When Lambda runs your function, it passes a context object to the handler. This object provides 
methods and properties that provide information about the invocation, function, and execution 
environment.
Context methods
• getRemainingTimeInMillis() – Returns the number of milliseconds left before the 
execution times out.
Context properties
• functionName – The name of the Lambda function.
• functionVersion – The version of the function.
• invokedFunctionArn – The Amazon Resource Name (ARN) that's used to invoke the function. 
Indicates if the invoker speciﬁed a version number or alias.
• memoryLimitInMB – The amount of memory that's allocated for the function.
• awsRequestId – The identiﬁer of the invocation request.
• logGroupName – The log group for the function.
• logStreamName – The log stream for the function instance.
• identity – (mobile apps) Information about the Amazon Cognito identity that authorized the 
request.
• cognitoIdentityId – The authenticated Amazon Cognito identity.
• cognitoIdentityPoolId – The Amazon Cognito identity pool that authorized the 
invocation.
• clientContext – (mobile apps) Client context that's provided to Lambda by the client 
application.
• client.installation_id
• client.app_title
• client.app_version_name
• client.app_version_code
Context
520

AWS Lambda
Developer Guide
• client.app_package_name
• env.platform_version
• env.platform
• env.make
• env.model
• env.locale
• custom – Custom values that are set by the client application.
• callbackWaitsForEmptyEventLoop – Set to false to send the response right away when 
the callback runs, instead of waiting for the Node.js event loop to be empty. If this is false, any 
outstanding events continue to run during the next invocation.
The following example function logs context information and returns the location of the logs.
Example index.js ﬁle
exports.handler = async function(event, context) { 
  console.log('Remaining time: ', context.getRemainingTimeInMillis()) 
  console.log('Function name: ', context.functionName) 
  return context.logStreamName
}
Context
521

AWS Lambda
Developer Guide
Log and monitor Node.js Lambda functions
AWS Lambda automatically monitors Lambda functions on your behalf and sends logs to Amazon 
CloudWatch. Your Lambda function comes with a CloudWatch Logs log group and a log stream 
for each instance of your function. The Lambda runtime environment sends details about each 
invocation to the log stream, and relays logs and other output from your function's code. For more 
information, see Sending Lambda function logs to CloudWatch Logs.
This page describes how to produce log output from your Lambda function's code, and access logs 
using the AWS Command Line Interface, the Lambda console, or the CloudWatch console.
Sections
• Creating a function that returns logs
• Using Lambda advanced logging controls with Node.js
• Viewing logs in the Lambda console
• Viewing logs in the CloudWatch console
• Viewing logs using the AWS Command Line Interface (AWS CLI)
• Deleting logs
Creating a function that returns logs
To output logs from your function code, you can use methods on the console object, or any logging 
library that writes to stdout or stderr. The following example logs the values of environment 
variables and the event object.
Note
We recommend that you use techniques such as input validation and output encoding 
when logging inputs. If you log input data directly, an attacker might be able to use your 
code to make tampering hard to detect, forge log entries, or bypass log monitors. For 
more information, see Improper Output Neutralization for Logs in the Common Weakness 
Enumeration.
Example index.js ﬁle – Logging
exports.handler = async function(event, context) { 
Logging
522

AWS Lambda
Developer Guide
  console.log("ENVIRONMENT VARIABLES\n" + JSON.stringify(process.env, null, 2)) 
  console.info("EVENT\n" + JSON.stringify(event, null, 2)) 
  console.warn("Event not processed.") 
  return context.logStreamName
}
Example log format
START RequestId: c793869b-ee49-115b-a5b6-4fd21e8dedac Version: $LATEST
2019-06-07T19:11:20.562Z c793869b-ee49-115b-a5b6-4fd21e8dedac INFO ENVIRONMENT 
 VARIABLES
{ 
  "AWS_LAMBDA_FUNCTION_VERSION": "$LATEST", 
  "AWS_LAMBDA_LOG_GROUP_NAME": "/aws/lambda/my-function", 
  "AWS_LAMBDA_LOG_STREAM_NAME": "2019/06/07/[$LATEST]e6f4a0c4241adcd70c262d34c0bbc85c", 
  "AWS_EXECUTION_ENV": "AWS_Lambda_nodejs12.x", 
  "AWS_LAMBDA_FUNCTION_NAME": "my-function", 
  "PATH": "/var/lang/bin:/usr/local/bin:/usr/bin/:/bin:/opt/bin", 
  "NODE_PATH": "/opt/nodejs/node10/node_modules:/opt/nodejs/node_modules:/var/runtime/
node_modules", 
  ...
}
2019-06-07T19:11:20.563Z c793869b-ee49-115b-a5b6-4fd21e8dedac INFO EVENT
{ 
  "key": "value"
}
2019-06-07T19:11:20.564Z c793869b-ee49-115b-a5b6-4fd21e8dedac WARN Event not processed.
END RequestId: c793869b-ee49-115b-a5b6-4fd21e8dedac
REPORT RequestId: c793869b-ee49-115b-a5b6-4fd21e8dedac Duration: 128.83 ms Billed 
 Duration: 200 ms Memory Size: 128 MB Max Memory Used: 74 MB Init Duration: 166.62 ms 
 XRAY TraceId: 1-5d9d007f-0a8c7fd02xmpl480aed55ef0 SegmentId: 3d752xmpl1bbe37e Sampled: 
 true
The Node.js runtime logs the START, END, and REPORT lines for each invocation. It adds a 
timestamp, request ID, and log level to each entry logged by the function. The report line provides 
the following details.
REPORT line data ﬁelds
• RequestId – The unique request ID for the invocation.
• Duration – The amount of time that your function's handler method spent processing the event.
• Billed Duration – The amount of time billed for the invocation.
Creating a function that returns logs
523

AWS Lambda
Developer Guide
• Memory Size – The amount of memory allocated to the function.
• Max Memory Used – The amount of memory used by the function. When invocations share an 
execution environment, Lambda reports the maximum memory used across all invocations. This 
behavior might result in a higher than expected reported value.
• Init Duration – For the ﬁrst request served, the amount of time it took the runtime to load the 
function and run code outside of the handler method.
• XRAY TraceId – For traced requests, the AWS X-Ray trace ID.
• SegmentId – For traced requests, the X-Ray segment ID.
• Sampled – For traced requests, the sampling result.
You can view logs in the Lambda console, in the CloudWatch Logs console, or from the command 
line.
Using Lambda advanced logging controls with Node.js
To give you more control over how your functions’ logs are captured, processed, and consumed, 
you can conﬁgure the following logging options for supported Node.js runtimes:
• Log format - select between plain text and structured JSON format for your function’s logs
• Log level - for logs in JSON format, choose the detail level of the logs Lambda sends to Amazon 
CloudWatch, such as ERROR, DEBUG, or INFO
• Log group - choose the CloudWatch log group your function sends logs to
For more information about these logging options, and instructions on how to conﬁgure your 
function to use them, see the section called “Conﬁguring advanced logging controls for Lambda 
functions”.
To use the log format and log level options with your Node.js Lambda functions, see the guidance 
in the following sections.
Using structured JSON logs with Node.js
If you select JSON for your function’s log format, Lambda will send logs output using the console 
methods of console.trace, console.debug, console.log, console.info, console.error, 
and console.warn to CloudWatch as structured JSON. Each JSON log object contains at least 
four key value pairs with the following keys:
Using Lambda advanced logging controls with Node.js
524

AWS Lambda
Developer Guide
• "timestamp" - the time the log message was generated
• "level" - the log level assigned to the message
• "message" - the contents of the log message
• "requestId" - the unique request ID for the function invocation
Depending on the logging method that your function uses, this JSON object may also contain 
additional key pairs. For example, if your function uses console methods to log error objects 
using multiple arguments, the JSON object will contain extra key value pairs with the keys
errorMessage, errorType, and stackTrace.
If your code already uses another logging library, such as Powertools for AWS Lambda, to produce 
JSON structured logs, you don’t need to make any changes. Lambda doesn’t double-encode 
any logs that are already JSON encoded, so your function’s application logs will continue to be 
captured as before.
For more information about using the Powertools for AWS Lambda logging package to create 
JSON structured logs in the Node.js runtime, see the section called “Logging”.
Example JSON formatted log outputs
The following examples shows how various log outputs generated using the console methods 
with single and multiple arguments are captured in CloudWatch Logs when you set your function's 
log format to JSON.
The ﬁrst example uses the console.error method to output a simple string.
Example Node.js logging code
export const handler = async (event) => { 
  console.error("This is a warning message"); 
  ...
}
Example JSON log record
{ 
    "timestamp":"2023-11-01T00:21:51.358Z", 
    "level":"ERROR", 
    "message":"This is a warning message", 
    "requestId":"93f25699-2cbf-4976-8f94-336a0aa98c6f"
Using Lambda advanced logging controls with Node.js
525

AWS Lambda
Developer Guide
}
You can also output more complex structured log messages using either single or multiple 
arguments with the console methods. In the next example, you use console.log to output two 
key value pairs using a single argument. Note that the "message" ﬁeld in the JSON object Lambda 
sends to CloudWatch Logs is not stringiﬁed.
Example Node.js logging code
export const handler = async (event) => { 
  console.log({data: 12.3, flag: false}); 
  ...
}
Example JSON log record
{ 
    "timestamp": "2023-12-08T23:21:04.664Z", 
    "level": "INFO", 
    "requestId": "405a4537-9226-4216-ac59-64381ec8654a", 
    "message": { 
        "data": 12.3, 
        "flag": false 
    }
}
In the next example, you again use the console.log method to create a log output. This time, the 
method takes two arguments, a map containing two key value pairs and an identifying string. Note 
that in this case, because you have supplied two arguments, Lambda stringiﬁes the "message"
ﬁeld.
Example Node.js logging code
export const handler = async (event) => { 
  console.log('Some object - ', {data: 12.3, flag: false}); 
  ...
}
Example JSON log record
{ 
Using Lambda advanced logging controls with Node.js
526

AWS Lambda
Developer Guide
    "timestamp": "2023-12-08T23:21:04.664Z", 
    "level": "INFO", 
    "requestId": "405a4537-9226-4216-ac59-64381ec8654a", 
    "message": "Some object -  { data: 12.3, flag: false }"
}
Lambda assigns outputs generated using console.log the log level INFO.
The ﬁnal example shows how error objects can be output to CloudWatch Logs using the console
methods. Note that when you log error objects using multiple arguments, Lambda adds the ﬁelds
errorMessage, errorType, and stackTrace to the log output.
Example Node.js logging code
export const handler = async (event) => { 
  let e1 = new ReferenceError("some reference error"); 
  let e2 = new SyntaxError("some syntax error"); 
  console.log(e1); 
  console.log("errors logged - ", e1, e2);
};
Example JSON log record
{ 
    "timestamp": "2023-12-08T23:21:04.632Z", 
    "level": "INFO", 
    "requestId": "405a4537-9226-4216-ac59-64381ec8654a", 
    "message": { 
        "errorType": "ReferenceError", 
        "errorMessage": "some reference error", 
        "stackTrace": [ 
            "ReferenceError: some reference error", 
            "    at Runtime.handler (file:///var/task/index.mjs:3:12)", 
            "    at Runtime.handleOnceNonStreaming (file:///var/runtime/
index.mjs:1173:29)" 
        ] 
    }
}
{ 
    "timestamp": "2023-12-08T23:21:04.646Z", 
    "level": "INFO", 
Using Lambda advanced logging controls with Node.js
527

AWS Lambda
Developer Guide
    "requestId": "405a4537-9226-4216-ac59-64381ec8654a", 
    "message": "errors logged -  ReferenceError: some reference error
\n    at Runtime.handler (file:///var/task/index.mjs:3:12)\n    at 
 Runtime.handleOnceNonStreaming  
    (file:///var/runtime/index.mjs:1173:29) SyntaxError: some syntax 
 error\n    at Runtime.handler (file:///var/task/index.mjs:4:12)\n    at 
 Runtime.handleOnceNonStreaming  
    (file:///var/runtime/index.mjs:1173:29)", 
    "errorType": "ReferenceError", 
    "errorMessage": "some reference error", 
    "stackTrace": [ 
        "ReferenceError: some reference error", 
        "    at Runtime.handler (file:///var/task/index.mjs:3:12)", 
        "    at Runtime.handleOnceNonStreaming (file:///var/runtime/index.mjs:1173:29)" 
    ]
}
When logging multiple error types, the extra ﬁelds errorMessage, errorType, and stackTrace
are extracted from the ﬁrst error type supplied to the console method.
Using embedded metric format (EMF) client libraries with structured JSON logs
AWS provides open-sourced client libraries for Node.js which you can use to create embedded 
metric format (EMF) logs. If you have existing functions that use these libraries and you change 
your function's log format to JSON, CloudWatch may no longer recognize the metrics emitted by 
your code.
If your code currently emits EMF logs directly using console.log or by using Powertools for AWS 
Lambda (TypeScript), CloudWatch will also be unable to parse these if you change your function's 
log format to JSON.
Important
To ensure that your functions' EMF logs continue to be properly parsed by CloudWatch, 
update your EMF and Powertools for AWS Lambda libraries to the latest versions. If 
switching to the JSON log format, we also recommend that you carry out testing to ensure 
compatibility with your function's embedded metrics. If your code emits EMF logs directly 
using console.log, change your code to output those metrics directly to stdout as 
shown in the following code example.
Using Lambda advanced logging controls with Node.js
528

AWS Lambda
Developer Guide
Example code emitting embedded metrics to stdout
process.stdout.write(JSON.stringify( 
    { 
        "_aws": { 
            "Timestamp": Date.now(), 
            "CloudWatchMetrics": [{ 
                "Namespace": "lambda-function-metrics", 
                "Dimensions": [["functionVersion"]], 
                "Metrics": [{ 
                    "Name": "time", 
                    "Unit": "Milliseconds", 
                    "StorageResolution": 60 
                }] 
            }] 
        }, 
        "functionVersion": "$LATEST", 
        "time": 100, 
        "requestId": context.awsRequestId 
    }
) + "\n")
Using log-level ﬁltering with Node.js
For AWS Lambda to ﬁlter your application logs according to their log level, your function must use 
JSON formatted logs. You can achieve this in two ways:
• Create log outputs using the standard console methods and conﬁgure your function to use JSON 
log formatting. AWS Lambda then ﬁlters your log outputs using the “level” key value pair in 
the JSON object described in the section called “Using structured JSON logs with Node.js”. To 
learn how to conﬁgure your function’s log format, see the section called “Conﬁguring advanced 
logging controls for Lambda functions”.
• Use another logging library or method to create JSON structured logs in your code that include 
a “level” key value pair deﬁning the level of the log output. For example, you can use Powertools 
for AWS Lambda to generate JSON structured log outputs from your code. See the section called 
“Logging” to learn more about using Powertools with the Node.js runtime.
For Lambda to ﬁlter your function's logs, you must also include a "timestamp" key value pair 
in your JSON log output. The time must be speciﬁed in valid RFC 3339 timestamp format. If you 
Using Lambda advanced logging controls with Node.js
529

AWS Lambda
Developer Guide
don't supply a valid timestamp, Lambda will assign the log the level INFO and add a timestamp 
for you.
When you conﬁgure your function to use log-level ﬁltering, you select the level of logs you want 
AWS Lambda to send to CloudWatch Logs from the following options:
Log level
Standard usage
TRACE (most detail)
The most ﬁne-grained information used to 
trace the path of your code's execution
DEBUG
Detailed information for system debugging
INFO
Messages that record the normal operation of 
your function
WARN
Messages about potential errors that may lead 
to unexpected behavior if unaddressed
ERROR
Messages about problems that prevent the 
code from performing as expected
FATAL (least detail)
Messages about serious errors that cause the 
application to stop functioning
Lambda sends logs of the selected level and lower to CloudWatch. For example, if you conﬁgure a 
log level of WARN, Lambda will send logs corresponding to the WARN, ERROR, and FATAL levels.
Viewing logs in the Lambda console
You can use the Lambda console to view log output after you invoke a Lambda function.
If your code can be tested from the embedded Code editor, you will ﬁnd logs in the execution 
results. When you use the console test feature to invoke a function, you'll ﬁnd Log output in the
Details section.
Viewing logs in the CloudWatch console
You can use the Amazon CloudWatch console to view logs for all Lambda function invocations.
Viewing logs in the Lambda console
530

AWS Lambda
Developer Guide
To view logs on the CloudWatch console
1.
Open the Log groups page on the CloudWatch console.
2.
Choose the log group for your function (/aws/lambda/your-function-name).
3.
Choose a log stream.
Each log stream corresponds to an instance of your function. A log stream appears when you 
update your Lambda function, and when additional instances are created to handle multiple 
concurrent invocations. To ﬁnd logs for a speciﬁc invocation, we recommend instrumenting your 
function with AWS X-Ray. X-Ray records details about the request and the log stream in the trace.
Viewing logs using the AWS Command Line Interface (AWS CLI)
The AWS CLI is an open-source tool that enables you to interact with AWS services using 
commands in your command line shell. To complete the steps in this section, you must have the
AWS CLI version 2.
You can use the AWS CLI to retrieve logs for an invocation using the --log-type command 
option. The response contains a LogResult ﬁeld that contains up to 4 KB of base64-encoded logs 
from the invocation.
Example retrieve a log ID
The following example shows how to retrieve a log ID from the LogResult ﬁeld for a function 
named my-function.
aws lambda invoke --function-name my-function out --log-type Tail
You should see the following output:
{ 
    "StatusCode": 200, 
    "LogResult": 
 "U1RBUlQgUmVxdWVzdElkOiA4N2QwNDRiOC1mMTU0LTExZTgtOGNkYS0yOTc0YzVlNGZiMjEgVmVyc2lvb...", 
    "ExecutedVersion": "$LATEST"
}
Viewing logs using the AWS Command Line Interface (AWS CLI)
531

AWS Lambda
Developer Guide
Example decode the logs
In the same command prompt, use the base64 utility to decode the logs. The following example 
shows how to retrieve base64-encoded logs for my-function.
aws lambda invoke --function-name my-function out --log-type Tail \
--query 'LogResult' --output text --cli-binary-format raw-in-base64-out | base64 --
decode
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the default 
setting, run aws configure set cli-binary-format raw-in-base64-out. For more 
information, see AWS CLI supported global command line options in the AWS Command Line 
Interface User Guide for Version 2.
You should see the following output:
START RequestId: 57f231fb-1730-4395-85cb-4f71bd2b87b8 Version: $LATEST
"AWS_SESSION_TOKEN": "AgoJb3JpZ2luX2VjELj...", "_X_AMZN_TRACE_ID": "Root=1-5d02e5ca-
f5792818b6fe8368e5b51d50;Parent=191db58857df8395;Sampled=0"",ask/lib:/opt/lib",
END RequestId: 57f231fb-1730-4395-85cb-4f71bd2b87b8
REPORT RequestId: 57f231fb-1730-4395-85cb-4f71bd2b87b8  Duration: 79.67 ms      Billed 
 Duration: 80 ms         Memory Size: 128 MB     Max Memory Used: 73 MB
The base64 utility is available on Linux, macOS, and Ubuntu on Windows. macOS users may need 
to use base64 -D.
Example get-logs.sh script
In the same command prompt, use the following script to download the last ﬁve log events. The 
script uses sed to remove quotes from the output ﬁle, and sleeps for 15 seconds to allow time for 
the logs to become available. The output includes the response from Lambda and the output from 
the get-log-events command.
Copy the contents of the following code sample and save in your Lambda project directory as get-
logs.sh.
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the default 
setting, run aws configure set cli-binary-format raw-in-base64-out. For more 
information, see AWS CLI supported global command line options in the AWS Command Line 
Interface User Guide for Version 2.
Viewing logs using the AWS Command Line Interface (AWS CLI)
532

AWS Lambda
Developer Guide
#!/bin/bash
aws lambda invoke --function-name my-function --cli-binary-format raw-in-base64-out --
payload '{"key": "value"}' out
sed -i'' -e 's/"//g' out
sleep 15
aws logs get-log-events --log-group-name /aws/lambda/my-function --log-stream-
name stream1 --limit 5
Example macOS and Linux (only)
In the same command prompt, macOS and Linux users may need to run the following command to 
ensure the script is executable.
chmod -R 755 get-logs.sh
Example retrieve the last ﬁve log events
In the same command prompt, run the following script to get the last ﬁve log events.
./get-logs.sh
You should see the following output:
{ 
    "StatusCode": 200, 
    "ExecutedVersion": "$LATEST"
}
{ 
    "events": [ 
        { 
            "timestamp": 1559763003171, 
            "message": "START RequestId: 4ce9340a-b765-490f-ad8a-02ab3415e2bf Version: 
 $LATEST\n", 
            "ingestionTime": 1559763003309 
        }, 
        { 
            "timestamp": 1559763003173, 
            "message": "2019-06-05T19:30:03.173Z\t4ce9340a-b765-490f-ad8a-02ab3415e2bf
\tINFO\tENVIRONMENT VARIABLES\r{\r  \"AWS_LAMBDA_FUNCTION_VERSION\": \"$LATEST\",
\r ...", 
            "ingestionTime": 1559763018353 
Viewing logs using the AWS Command Line Interface (AWS CLI)
533

AWS Lambda
Developer Guide
        }, 
        { 
            "timestamp": 1559763003173, 
            "message": "2019-06-05T19:30:03.173Z\t4ce9340a-b765-490f-ad8a-02ab3415e2bf
\tINFO\tEVENT\r{\r  \"key\": \"value\"\r}\n", 
            "ingestionTime": 1559763018353 
        }, 
        { 
            "timestamp": 1559763003218, 
            "message": "END RequestId: 4ce9340a-b765-490f-ad8a-02ab3415e2bf\n", 
            "ingestionTime": 1559763018353 
        }, 
        { 
            "timestamp": 1559763003218, 
            "message": "REPORT RequestId: 4ce9340a-b765-490f-ad8a-02ab3415e2bf
\tDuration: 26.73 ms\tBilled Duration: 27 ms \tMemory Size: 128 MB\tMax Memory Used: 75 
 MB\t\n", 
            "ingestionTime": 1559763018353 
        } 
    ], 
    "nextForwardToken": "f/34783877304859518393868359594929986069206639495374241795", 
    "nextBackwardToken": "b/34783877303811383369537420289090800615709599058929582080"
}
Deleting logs
Log groups aren't deleted automatically when you delete a function. To avoid storing logs 
indeﬁnitely, delete the log group, or conﬁgure a retention period after which logs are deleted 
automatically.
Deleting logs
534

AWS Lambda
Developer Guide
Instrumenting Node.js code in AWS Lambda
Lambda integrates with AWS X-Ray to help you trace, debug, and optimize Lambda applications. 
You can use X-Ray to trace a request as it traverses resources in your application, which may include 
Lambda functions and other AWS services.
To send tracing data to X-Ray, you can use one of two SDK libraries:
• AWS Distro for OpenTelemetry (ADOT) – A secure, production-ready, AWS-supported distribution 
of the OpenTelemetry (OTel) SDK.
• AWS X-Ray SDK for Node.js – An SDK for generating and sending trace data to X-Ray.
Each of the SDKs oﬀer ways to send your telemetry data to the X-Ray service. You can then use X-
Ray to view, ﬁlter, and gain insights into your application's performance metrics to identify issues 
and opportunities for optimization.
Important
The X-Ray and Powertools for AWS Lambda SDKs are part of a tightly integrated 
instrumentation solution oﬀered by AWS. The ADOT Lambda Layers are part of an 
industry-wide standard for tracing instrumentation that collect more data in general, but 
may not be suited for all use cases. You can implement end-to-end tracing in X-Ray using 
either solution. To learn more about choosing between them, see Choosing between the 
AWS Distro for Open Telemetry and X-Ray SDKs.
Sections
• Using ADOT to instrument your Node.js functions
• Using the X-Ray SDK to instrument your Node.js functions
• Activating tracing with the Lambda console
• Activating tracing with the Lambda API
• Activating tracing with AWS CloudFormation
• Interpreting an X-Ray trace
• Storing runtime dependencies in a layer (X-Ray SDK)
Tracing
535

AWS Lambda
Developer Guide
Using ADOT to instrument your Node.js functions
ADOT provides fully managed Lambda layers that package everything you need to collect 
telemetry data using the OTel SDK. By consuming this layer, you can instrument your Lambda 
functions without having to modify any function code. You can also conﬁgure your layer to do 
custom initialization of OTel. For more information, see Custom conﬁguration for the ADOT 
Collector on Lambda in the ADOT documentation.
For Node.js runtimes, you can add the AWS managed Lambda layer for ADOT Javascript to 
automatically instrument your functions. For detailed instructions on how to add this layer, see
AWS Distro for OpenTelemetry Lambda Support for JavaScript in the ADOT documentation.
Using the X-Ray SDK to instrument your Node.js functions
To record details about calls that your Lambda function makes to other resources in your 
application, you can also use the AWS X-Ray SDK for Node.js. To get the SDK, add the aws-xray-
sdk-core package to your application's dependencies.
Example blank-nodejs/package.json
{ 
  "name": "blank-nodejs", 
  "version": "1.0.0", 
  "private": true, 
  "devDependencies": { 
    "jest": "29.7.0" 
  }, 
  "dependencies": { 
    "@aws-sdk/client-lambda": "3.345.0", 
     "aws-xray-sdk-core": "3.5.3"
  }, 
  "scripts": { 
    "test": "jest" 
  }
}
To instrument AWS SDK clients in the AWS SDK for JavaScript v3, wrap the client instance with the
captureAWSv3Client method.
Using ADOT to instrument your Node.js functions
536

AWS Lambda
Developer Guide
Example blank-nodejs/function/index.js – Tracing an AWS SDK client
const AWSXRay = require('aws-xray-sdk-core');
const { LambdaClient, GetAccountSettingsCommand } = require('@aws-sdk/client-lambda');
// Create client outside of handler to reuse
const lambda = AWSXRay.captureAWSv3Client(new LambdaClient());
// Handler
exports.handler = async function(event, context) { 
    event.Records.forEach(record => { 
  ...
The Lambda runtime sets some environment variables to conﬁgure the X-Ray SDK. For example, 
Lambda sets AWS_XRAY_CONTEXT_MISSING to LOG_ERROR to avoid throwing runtime errors from 
the X-Ray SDK. To set a custom context missing strategy, override the environment variable in 
your function conﬁguration to have no value, and then you can set the context missing strategy 
programmatically.
Example Example initialization code
const AWSXRay = require('aws-xray-sdk-core');
// Configure the context missing strategy to do nothing
AWSXRay.setContextMissingStrategy(() => {});
For more information, see the section called “Environment variables”.
After you add the correct dependencies and make the necessary code changes, activate tracing in 
your function's conﬁguration via the Lambda console or the API.
Activating tracing with the Lambda console
To toggle active tracing on your Lambda function with the console, follow these steps:
To turn on active tracing
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose Conﬁguration and then choose Monitoring and operations tools.
Activating tracing with the Lambda console
537

AWS Lambda
Developer Guide
4.
Under Additional monitoring tools, choose Edit.
5.
Under CloudWatch Application Signals and AWS X-Ray, choose Enable for Lambda service 
traces.
6.
Choose Save.
Activating tracing with the Lambda API
Conﬁgure tracing on your Lambda function with the AWS CLI or AWS SDK, use the following API 
operations:
• UpdateFunctionConﬁguration
• GetFunctionConﬁguration
• CreateFunction
The following example AWS CLI command enables active tracing on a function named my-
function.
aws lambda update-function-configuration --function-name my-function \
--tracing-config Mode=Active
Tracing mode is part of the version-speciﬁc conﬁguration when you publish a version of your 
function. You can't change the tracing mode on a published version.
Activating tracing with AWS CloudFormation
To activate tracing on an AWS::Lambda::Function resource in an AWS CloudFormation 
template, use the TracingConfig property.
Example function-inline.yml – Tracing conﬁguration
Resources: 
  function: 
    Type: AWS::Lambda::Function
    Properties: 
       TracingConfig: 
        Mode: Active
      ...
Activating tracing with the Lambda API
538

AWS Lambda
Developer Guide
For an AWS Serverless Application Model (AWS SAM) AWS::Serverless::Function resource, 
use the Tracing property.
Example template.yml – Tracing conﬁguration
Resources: 
  function: 
    Type: AWS::Serverless::Function
    Properties: 
       Tracing: Active
      ...
Interpreting an X-Ray trace
Your function needs permission to upload trace data to X-Ray. When you activate tracing in 
the Lambda console, Lambda adds the required permissions to your function's execution role. 
Otherwise, add the AWSXRayDaemonWriteAccess policy to the execution role.
After you've conﬁgured active tracing, you can observe speciﬁc requests through your application. 
The  X-Ray service graph shows information about your application and all its components. The 
following example shows an application with two functions. The primary function processes events 
and sometimes returns errors. The second function at the top processes errors that appear in the 
ﬁrst's log group and uses the AWS SDK to call X-Ray, Amazon Simple Storage Service (Amazon S3), 
and Amazon CloudWatch Logs.
X-Ray doesn't trace all requests to your application. X-Ray applies a sampling algorithm to ensure 
that tracing is eﬃcient, while still providing a representative sample of all requests. The sampling 
Interpreting an X-Ray trace
539

AWS Lambda
Developer Guide
rate is 1 request per second and 5 percent of additional requests. You can't conﬁgure the X-Ray 
sampling rate for your functions.
In X-Ray, a trace records information about a request that is processed by one or more services. 
Lambda records 2 segments per trace, which creates two nodes on the service graph. The following 
image highlights these two nodes:
The ﬁrst node on the left represents the Lambda service, which receives the invocation request. 
The second node represents your speciﬁc Lambda function. The following example shows a trace 
with these two segments. Both are named my-function, but one has an origin of AWS::Lambda
and the other has an origin of AWS::Lambda::Function. If the AWS::Lambda segment shows an 
error, the Lambda service had an issue. If the AWS::Lambda::Function segment shows an error, 
your function had an issue.
This example expands the AWS::Lambda::Function segment to show its three subsegments.
Interpreting an X-Ray trace
540

AWS Lambda
Developer Guide
Note
AWS is currently implementing changes to the Lambda service. Due to these changes, you 
may see minor diﬀerences between the structure and content of system log messages and 
trace segments emitted by diﬀerent Lambda functions in your AWS account.
The example trace shown here illustrates the old-style function segment. The diﬀerences 
between the old- and new-style segments are described in the following paragraphs.
These changes will be implemented during the coming weeks, and all functions in all AWS 
Regions except the China and GovCloud regions will transition to use the new-format log 
messages and trace segments.
The old-style function segment contains the following subsegments:
• Initialization – Represents time spent loading your function and running initialization code. This 
subsegment only appears for the ﬁrst event that each instance of your function processes.
• Invocation – Represents the time spent running your handler code.
• Overhead – Represents the time the Lambda runtime spends preparing to handle the next event.
The new-style function segment doesn't contain an Invocation subsegment. Instead, customer 
subsegments are attached directly to the function segment. For more information about the 
structure of the old- and new-style function segments, see the section called “Understanding X-
Ray traces”.
You can also instrument HTTP clients, record SQL queries, and create custom subsegments with 
annotations and metadata. For more information, see the AWS X-Ray SDK for Node.js in the AWS 
X-Ray Developer Guide.
Pricing
You can use X-Ray tracing for free each month up to a certain limit as part of the AWS 
Free Tier. Beyond that threshold, X-Ray charges for trace storage and retrieval. For more 
information, see AWS X-Ray pricing.
Interpreting an X-Ray trace
541

AWS Lambda
Developer Guide
Storing runtime dependencies in a layer (X-Ray SDK)
If you use the X-Ray SDK to instrument AWS SDK clients your function code, your deployment 
package can become quite large. To avoid uploading runtime dependencies every time you update 
your function code, package the X-Ray SDK in a Lambda layer.
The following example shows an AWS::Serverless::LayerVersion resource that stores the 
AWS X-Ray SDK for Node.js.
Example template.yml – Dependencies layer
Resources: 
  function: 
    Type: AWS::Serverless::Function
    Properties: 
      CodeUri: function/. 
      Tracing: Active 
       Layers: 
        - !Ref libs
      ... 
   libs: 
    Type: AWS::Serverless::LayerVersion
    Properties: 
      LayerName: blank-nodejs-lib 
      Description: Dependencies for the blank sample app. 
      ContentUri: lib/. 
      CompatibleRuntimes: 
        - nodejs22.x
With this conﬁguration, you update the library layer only if you change your runtime dependencies. 
Since the function deployment package contains only your code, this can help reduce upload times.
Creating a layer for dependencies requires build changes to generate the layer archive prior to 
deployment. For a working example, see the blank-nodejs sample application.
Storing runtime dependencies in a layer (X-Ray SDK)
542