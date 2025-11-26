# Building Lambda functions with Ruby

AWS Lambda
Developer Guide
Building Lambda functions with Ruby
You can run Ruby code in AWS Lambda. Lambda provides runtimes for Ruby that run your code 
to process events. Your code runs in an environment that includes the AWS SDK for Ruby, with 
credentials from an AWS Identity and Access Management (IAM) role that you manage. To learn 
more about the SDK versions included with the Ruby runtimes, see the section called “Runtime-
included SDK versions”.
Lambda supports the following Ruby runtimes.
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
Ruby 3.4
ruby3.4
Amazon 
Linux 2023
Not 
scheduled
Not 
scheduled
Not 
scheduled
Ruby 3.3
ruby3.3
Amazon 
Linux 2023
Mar 31, 2027
Apr 30, 2027
May 31, 2027
Ruby 3.2
ruby3.2
Amazon 
Linux 2
Mar 31, 2026
Apr 30, 2026
May 31, 2026
To create a Ruby function
1.
Open the Lambda console.
2.
Choose Create function.
3.
Conﬁgure the following settings:
• Function name: Enter a name for the function.
• Runtime: Choose Ruby 3.4.
4.
Choose Create function.
The console creates a Lambda function with a single source ﬁle named lambda_function.rb. 
You can edit this ﬁle and add more ﬁles in the built-in code editor. In the DEPLOY section, choose
693

AWS Lambda
Developer Guide
Deploy to update your function's code. Then, to run your code, choose Create test event in the
TEST EVENTS section.
The lambda_function.rb ﬁle exports a function named lambda_handler that takes an event 
object and a context object. This is the handler function that Lambda calls when the function is 
invoked. The Ruby function runtime gets invocation events from Lambda and passes them to the 
handler. In the function conﬁguration, the handler value is lambda_function.lambda_handler.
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
• Runtime-included SDK versions
• Enabling Yet Another Ruby JIT (YJIT)
• Deﬁne Lambda function handler in Ruby
• Deploy Ruby Lambda functions with .zip ﬁle archives
• Deploy Ruby Lambda functions with container images
• Working with layers for Ruby Lambda functions
• Using the Lambda context object to retrieve Ruby function information
• Log and monitor Ruby Lambda functions
• Instrumenting Ruby code in AWS Lambda
Runtime-included SDK versions
The version of the AWS SDK included in the Ruby runtime depends on the runtime version and 
your AWS Region. The AWS SDK for Ruby is designed to be modular and is separated by AWS 
Runtime-included SDK versions
694

AWS Lambda
Developer Guide
service. To ﬁnd the version number of a particular service gem included in the runtime you're 
using, create a Lambda function with code in the following format. Replace aws-sdk-s3 and
Aws::S3with the name of the service gems your code uses.
require 'aws-sdk-s3'
def lambda_handler(event:, context:) 
  puts "Service gem version: #{Aws::S3::GEM_VERSION}" 
  puts "Core version: #{Aws::CORE_GEM_VERSION}"
end
Enabling Yet Another Ruby JIT (YJIT)
The Ruby 3.2 runtime supports YJIT, a lightweight, minimalistic Ruby JIT compiler. YJIT provides 
signiﬁcantly higher performance, but also uses more memory than the Ruby interpreter. YJIT is 
recommended for Ruby on Rails workloads.
YJIT is not enabled by default. To enable YJIT for a Ruby 3.2 function, set the RUBY_YJIT_ENABLE
environment variable to 1. To conﬁrm that YJIT is enabled, print the result of the
RubyVM::YJIT.enabled? method.
Example — Conﬁrm that YJIT is enabled
puts(RubyVM::YJIT.enabled?())
# => true
Enabling Yet Another Ruby JIT (YJIT)
695

AWS Lambda
Developer Guide
Deﬁne Lambda function handler in Ruby
The Lambda function handler is the method in your function code that processes events. When 
your function is invoked, Lambda runs the handler method. Your function runs until the handler 
returns a response, exits, or times out.
Topics
• Ruby handler basics
• Code best practices for Ruby Lambda functions
Ruby handler basics
In the following example, the ﬁle function.rb deﬁnes a handler method named handler. The 
handler function takes two objects as input and returns a JSON document.
Example function.rb
require 'json'
def handler(event:, context:) 
    { event: JSON.generate(event), context: JSON.generate(context.inspect) }
end
In your function conﬁguration, the handler setting tells Lambda where to ﬁnd the handler. For 
the preceding example, the correct value for this setting is function.handler. It includes two 
names separated by a dot: the name of the ﬁle and the name of the handler method.
You can also deﬁne your handler method in a class. The following example deﬁnes a handler 
method named process on a class named Handler in a module named LambdaFunctions.
Example source.rb
module LambdaFunctions 
  class Handler 
    def self.process(event:,context:) 
      "Hello!" 
    end 
  end
end
Handler
696

AWS Lambda
Developer Guide
In this case, the handler setting is source.LambdaFunctions::Handler.process.
The two objects that the handler accepts are the invocation event and context. The event is a 
Ruby object that contains the payload that's provided by the invoker. If the payload is a JSON 
document, the event object is a Ruby hash. Otherwise, it's a string. The context object has methods 
and properties that provide information about the invocation, the function, and the execution 
environment.
The function handler is executed every time your Lambda function is invoked. Static code outside 
of the handler is executed once per instance of the function. If your handler uses resources like SDK 
clients and database connections, you can create them outside of the handler method to reuse 
them for multiple invocations.
Each instance of your function can process multiple invocation events, but it only processes one 
event at a time. The number of instances processing an event at any given time is your function's
concurrency. For more information about the Lambda execution environment, see Understanding 
the Lambda execution environment lifecycle.
Code best practices for Ruby Lambda functions
Adhere to the guidelines in the following list to use best coding practices when building your 
Lambda functions:
• Separate the Lambda handler from your core logic. This allows you to make a more unit-
testable function. For example, in Ruby, this may look like:
def lambda_handler(event:, context:) 
    foo = event['foo'] 
    bar = event['bar'] 
     
    result = my_lambda_function(foo:, bar:)
end
def my_lambda_function(foo:, bar:) 
    // MyLambdaFunction logic here 
     
end
• Control the dependencies in your function's deployment package.  The AWS Lambda 
execution environment contains a number of libraries. For the Ruby runtime, these include the 
Code best practices for Ruby Lambda functions
697

AWS Lambda
Developer Guide
AWS SDK. To enable the latest set of features and security updates, Lambda will periodically 
update these libraries. These updates may introduce subtle changes to the behavior of your 
Lambda function. To have full control of the dependencies your function uses, package all of 
your dependencies with your deployment package.
• Minimize the complexity of your dependencies. Prefer simpler frameworks that load quickly on
execution environment startup.
• Minimize your deployment package size to its runtime necessities.  This will reduce the 
amount of time that it takes for your deployment package to be downloaded and unpacked 
ahead of invocation. For functions authored in Ruby, avoid uploading the entire AWS SDK library 
as part of your deployment package. Instead, selectively depend on the gems which pick up 
components of the SDK you need (e.g. the DynamoDB or Amazon S3 SDK gems).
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
Code best practices for Ruby Lambda functions
698

AWS Lambda
Developer Guide
• Do not use non-documented, non-public APIs in your Lambda function code. For AWS Lambda 
managed runtimes, Lambda periodically applies security and functional updates to Lambda's 
internal APIs. These internal API updates may be backwards-incompatible, leading to unintended 
consequences such as invocation failures if your function has a dependency on these non-public 
APIs. See the API reference for a list of publicly available APIs.
• Write idempotent code. Writing idempotent code for your functions ensures that duplicate 
events are handled the same way. Your code should properly validate events and gracefully 
handle duplicate events. For more information, see How do I make my Lambda function 
idempotent?.
Code best practices for Ruby Lambda functions
699

AWS Lambda
Developer Guide
Deploy Ruby Lambda functions with .zip ﬁle archives
Your AWS Lambda function’s code comprises a .rb ﬁle containing your function’s handler code, 
together with any additional dependencies (gems) your code depends on. To deploy this function 
code to Lambda, you use a deployment package. This package may either be a .zip ﬁle archive or a 
container image. For more information about using container images with Ruby, see Deploy Ruby 
Lambda functions with container images.
To create your deployment package as .zip ﬁle archive, you can use your command-line tool’s 
built-in .zip ﬁle archive utility, or any other .zip ﬁle utility such as 7zip. The examples shown in the 
following sections assume you’re using a command-line zip tool in a Linux or MacOS environment. 
To use the same commands in Windows, you can install the Windows Subsystem for Linux to get a 
Windows-integrated version of Ubuntu and Bash.
Note that Lambda uses POSIX ﬁle permissions, so you may need to set permissions for the 
deployment package folder before you create the .zip ﬁle archive.
The example commands in the following sections use the Bundler utility to add dependencies to 
your deployment package. To install bundler, run the following command.
gem install bundler
Sections
• Dependencies in Ruby
• Creating a .zip deployment package with no dependencies
• Creating a .zip deployment package with dependencies
• Creating a Ruby layer for your dependencies
• Creating .zip deployment packages with native libraries
• Creating and updating Ruby Lambda functions using .zip ﬁles
Dependencies in Ruby
For Lambda functions that use the Ruby runtime, a dependency can be any Ruby gem. When 
you deploy your function using a .zip archive, you can either add these dependencies to your .zip 
ﬁle with your function code or use a Lambda layer. A layer is a separate .zip ﬁle that can contain 
additional code and other content. To learn more about using Lambda layers, see Lambda layers.
Deploy .zip ﬁle archives
700

AWS Lambda
Developer Guide
The Ruby runtime includes the AWS SDK for Ruby. If your function uses the SDK, you don't need 
to bundle it with your code. However, to maintain full control of your dependencies, or to use a 
speciﬁc version of the SDK, you can add it to your function's deployment package. You can either 
include the SDK in your .zip ﬁle, or add it using a Lambda layer. Dependencies in your .zip ﬁle or in 
Lambda layers take precedence over versions included in the runtime. To ﬁnd out which version of 
the SDK for Ruby is included in your runtime version, see the section called “Runtime-included SDK 
versions”.
Under the AWS shared responsibility model, you are responsible for the management of any 
dependencies in your functions' deployment packages. This includes applying updates and security 
patches. To update dependencies in your function's deployment package, ﬁrst create a new .zip 
ﬁle and then upload it to Lambda. See Creating a .zip deployment package with dependencies and
Creating and updating Ruby Lambda functions using .zip ﬁles for more information.
Creating a .zip deployment package with no dependencies
If your function code has no dependencies, your .zip ﬁle contains only the .rb ﬁle with your 
function’s handler code. Use your preferred zip utility to create a .zip ﬁle with your .rb ﬁle at the 
root. If the .rb ﬁle is not at the root of your .zip ﬁle, Lambda won’t be able to run your code.
To learn how to deploy your .zip ﬁle to create a new Lambda function or update an existing one, 
see Creating and updating Ruby Lambda functions using .zip ﬁles.
Creating a .zip deployment package with dependencies
If your function code depends on additional Ruby gems, you can either add these dependencies 
to your .zip ﬁle with your function code or use a Lambda layer. The instructions in this section 
show you how to include dependencies in your .zip deployment package. For instructions on how 
to include your dependencies in a layer, see the section called “Creating a Ruby layer for your 
dependencies”.
Suppose your function code is saved in a ﬁle named lambda_function.rb in your 
project directory. The following example CLI commands create a .zip ﬁle named
my_deployment_package.zip containing your function code and its dependencies.
To create the deployment package
1.
In your project directory, create a Gemfile to specify your dependencies in.
Creating a .zip deployment package with no dependencies
701

AWS Lambda
Developer Guide
bundle init
2.
Using your preferred text editor, edit the Gemfile to specify your function's dependencies. For 
example, to use the TZInfo gem, edit your Gemfile to look like the following.
source "https://rubygems.org"
gem "tzinfo"
3.
Run the following command to install the gems speciﬁed in your Gemfile in your project 
directory. This command sets vendor/bundle as the default path for gem installations.
bundle config set --local path 'vendor/bundle' && bundle install
You should see output similar to the following.
Fetching gem metadata from https://rubygems.org/...........
Resolving dependencies...
Using bundler 2.4.13
Fetching tzinfo 2.0.6
Installing tzinfo 2.0.6
...
Note
To install gems globally again later, run the following command.
bundle config set --local system 'true'
4.
Create a .zip ﬁle archive containing the lambda_function.rb ﬁle with your function's 
handler code and the dependencies you installed in the previous step.
zip -r my_deployment_package.zip lambda_function.rb vendor
You should see output similar to the following.
adding: lambda_function.rb (deflated 37%) 
  adding: vendor/ (stored 0%) 
  adding: vendor/bundle/ (stored 0%) 
Creating a .zip deployment package with dependencies
702

AWS Lambda
Developer Guide
  adding: vendor/bundle/ruby/ (stored 0%) 
  adding: vendor/bundle/ruby/3.2.0/ (stored 0%) 
  adding: vendor/bundle/ruby/3.2.0/build_info/ (stored 0%) 
  adding: vendor/bundle/ruby/3.2.0/cache/ (stored 0%) 
  adding: vendor/bundle/ruby/3.2.0/cache/aws-eventstream-1.0.1.gem (deflated 36%)
...
Creating a Ruby layer for your dependencies
To learn how to package your Ruby dependencies into a Lambda layer, see the section called 
“Layers”.
Creating .zip deployment packages with native libraries
Many common Ruby gems such as nokogiri, nio4r, and mysql contain native extensions written 
in C. When you add libraries containing C code to your deployment package, you must build your 
package correctly to ensure that it’s compatible with the Lambda execution environment.
For production applications, we recommend building and deploying your code using the AWS 
Serverless Application Model (AWS SAM). In AWS SAM use the sam build --use-container
option to build your function inside a Lambda-like Docker container. To learn more about using 
AWS SAM to deploy your function code, see Building applications in the AWS SAM Developer Guide.
To create a .zip deployment package containing gems with native extensions without using AWS 
SAM, you can alternatively use a container to bundle your dependencies in an environment that 
is the same as the Lambda Ruby runtime environment. To complete these steps, you must have 
Docker installed on your build machine. To learn more about installing Docker, see Install Docker 
Engine.
To create a .zip deployment package in a Docker container
1.
Create a folder on your local build machine to save your container in. Inside that folder, create 
a ﬁle named dockerfile and paste the following code into it.
FROM public.ecr.aws/sam/build-ruby3.2:latest-x86_64
RUN gem update bundler  
CMD "/bin/bash"
2.
Inside the folder you created your dockerfile in, run the following command to create the 
Docker container.
Creating a Ruby layer for your dependencies
703

AWS Lambda
Developer Guide
docker build -t awsruby32 .
3.
Navigate to the project directory containing the .rb ﬁle with your function's handler code 
and the Gemfile specifying your function's dependencies. From inside that directory, run the 
following command to start the Lambda Ruby container.
Linux/MacOS
docker run --rm -it -v $PWD:/var/task -w /var/task awsruby32
Note
In MacOS, you might see a warning informing you that the requested image's 
platform does not match the detected host platform. Ignore this warning.
Windows PowerShell
docker run --rm -it -v ${pwd}:var/task -w /var/task awsruby32
When your container starts, you should see a bash prompt.
bash-4.2#
4.
Conﬁgure the bundle utility to install the gems speciﬁed in your Gemfile in a local vendor/
bundle directory and install your dependencies.
bash-4.2# bundle config set --local path 'vendor/bundle' && bundle install
5.
Create the .zip deployment package with your function code and its dependencies. In this 
example, the ﬁle containing your function's handler code is named lambda_function.rb.
bash-4.2# zip -r my_deployment_package.zip lambda_function.rb vendor
6.
Exit the container and return to your local project directory.
bash-4.2# exit
Creating .zip deployment packages with native libraries
704

AWS Lambda
Developer Guide
You can now use the .zip ﬁle deployment package to create or update your Lambda function. 
See Creating and updating Ruby Lambda functions using .zip ﬁles
Creating and updating Ruby Lambda functions using .zip ﬁles
After you have created your .zip deployment package, you can use it to create a new Lambda 
function or update an existing one. You can deploy your .zip package using the Lambda console, 
the AWS Command Line Interface, and the Lambda API. You can also create and update Lambda 
functions using AWS Serverless Application Model (AWS SAM) and AWS CloudFormation.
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
Creating and updating Ruby Lambda functions using .zip ﬁles
705

AWS Lambda
Developer Guide
If your .zip ﬁle is less than 50MB, you can create or update a function by uploading the ﬁle directly 
from your local machine. For .zip ﬁles greater than 50MB, you must upload your package to an 
Amazon S3 bucket ﬁrst. For instructions on how to upload a ﬁle to an Amazon S3 bucket using the 
AWS Management Console, see Getting started with Amazon S3. To upload ﬁles using the AWS CLI, 
see Move objects in the AWS CLI User Guide.
Note
You cannot change the deployment package type (.zip or container image) for an existing 
function. For example, you cannot convert a container image function to use a .zip ﬁle 
archive. You must create a new function.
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
Creating and updating Ruby Lambda functions using .zip ﬁles
706

AWS Lambda
Developer Guide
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
Creating and updating Ruby Lambda functions using .zip ﬁles
707

AWS Lambda
Developer Guide
Creating and updating functions with .zip ﬁles using the AWS CLI
You can can use the AWS CLI to create a new function or to update an existing one using a .zip 
ﬁle. Use the create-function and update-function-code commands to deploy your .zip package. 
If your .zip ﬁle is smaller than 50MB, you can upload the .zip package from a ﬁle location on your 
local build machine. For larger ﬁles, you must upload your .zip package from an Amazon S3 bucket. 
For instructions on how to upload a ﬁle to an Amazon S3 bucket using the AWS CLI, see Move 
objects in the AWS CLI User Guide.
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
--runtime ruby3.2 --handler lambda_function.lambda_handler \
--role arn:aws:iam::111122223333:role/service-role/my-lambda-role \
--zip-file fileb://myFunction.zip
Creating and updating Ruby Lambda functions using .zip ﬁles
708

AWS Lambda
Developer Guide
To specify the location of .zip ﬁle in an Amazon S3 bucket, use the --code option as shown in 
the following example command. You only need to use the S3ObjectVersion parameter for 
versioned objects.
aws lambda create-function --function-name myFunction \
--runtime ruby3.2 --handler lambda_function.lambda_handler \
--role arn:aws:iam::111122223333:role/service-role/my-lambda-role \
--code S3Bucket=amzn-s3-demo-
bucket,S3Key=myFileName.zip,S3ObjectVersion=myObjectVersion
To update an existing function using the CLI, you specify the the name of your function using the
--function-name parameter. You must also specify the location of the .zip ﬁle you want to use 
to update your function code. If your .zip ﬁle is located in a folder on your local build machine, use 
the --zip-file option to specify the ﬁle path, as shown in the following example command.
aws lambda update-function-code --function-name myFunction \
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
Creating and updating Ruby Lambda functions using .zip ﬁles
709

AWS Lambda
Developer Guide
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
Creating and updating Ruby Lambda functions using .zip ﬁles
710

AWS Lambda
Developer Guide
• Runtime - Set to your chosen runtime
The .zip ﬁle that AWS CloudFormation generates cannot exceed 4MB. To learn more about 
deploying functions using .zip ﬁle in AWS CloudFormation, see AWS::Lambda::Function in the AWS 
CloudFormation User Guide.
Creating and updating Ruby Lambda functions using .zip ﬁles
711

AWS Lambda
Developer Guide
Deploy Ruby Lambda functions with container images
There are three ways to build a container image for a Ruby Lambda function:
• Using an AWS base image for Ruby
The AWS base images are preloaded with a language runtime, a runtime interface client to 
manage the interaction between Lambda and your function code, and a runtime interface 
emulator for local testing.
• Using an AWS OS-only base image
AWS OS-only base images contain an Amazon Linux distribution and the runtime interface 
emulator. These images are commonly used to create container images for compiled languages, 
such as Go and Rust, and for a language or language version that Lambda doesn't provide a base 
image for, such as Node.js 19. You can also use OS-only base images to implement a custom 
runtime. To make the image compatible with Lambda, you must include the runtime interface 
client for Ruby in the image.
• Using a non-AWS base image
You can use an alternative base image from another container registry, such as Alpine Linux 
or Debian. You can also use a custom image created by your organization. To make the image 
compatible with Lambda, you must include the runtime interface client for Ruby in the image.
Tip
To reduce the time it takes for Lambda container functions to become active, see Use 
multi-stage builds in the Docker documentation. To build eﬃcient container images, follow 
the Best practices for writing Dockerﬁles.
This page explains how to build, test, and deploy container images for Lambda.
Topics
• AWS base images for Ruby
• Using an AWS base image for Ruby
• Using an alternative base image with the runtime interface client
Deploy container images
712

AWS Lambda
Developer Guide
AWS base images for Ruby
AWS provides the following base images for Ruby:
Tags
Runtime
Operating 
system
Dockerﬁle
Deprecation
3.4
Ruby 3.4
Amazon 
Linux 2023
Dockerﬁle for Ruby 3.4 on 
GitHub
Not scheduled
3.3
Ruby 3.3
Amazon 
Linux 2023
Dockerﬁle for Ruby 3.3 on 
GitHub
Mar 31, 2027
3.2
Ruby 3.2
Amazon 
Linux 2
Dockerﬁle for Ruby 3.2 on 
GitHub
Mar 31, 2026
Amazon ECR repository: gallery.ecr.aws/lambda/ruby
Using an AWS base image for Ruby
Prerequisites
To complete the steps in this section, you must have the following:
• AWS CLI version 2
• Docker (minimum version 25.0.0)
• The Docker buildx plugin.
• Ruby
Creating an image from a base image
To create a container image for Ruby
1.
Create a directory for the project, and then switch to that directory.
mkdir example
cd example
AWS base images for Ruby
713

AWS Lambda
Developer Guide
2.
Create a new ﬁle called Gemfile. This is where you list your application's required RubyGems 
packages. The AWS SDK for Ruby is available from RubyGems. You should choose speciﬁc AWS 
service gems to install. For example, to use the Ruby gem for Lambda, your Gemﬁle should 
look like this:
source 'https://rubygems.org'
gem 'aws-sdk-lambda'
Alternatively, the aws-sdk gem contains every available AWS service gem. This gem is very 
large. We recommend that you use it only if you depend on many AWS services.
3.
Install the dependencies speciﬁed in the Gemﬁle using bundle install.
bundle install
4.
Create a new ﬁle called lambda_function.rb. You can add the following sample function 
code to the ﬁle for testing, or use your own.
Example Ruby function
module LambdaFunction 
  class Handler 
    def self.process(event:,context:) 
      "Hello from Lambda!" 
    end 
  end
end
5.
Create a new Dockerﬁle. The following is an example Dockerﬁle that uses an AWS base image. 
This Dockerﬁles uses the following conﬁguration:
• Set the FROM property to the URI of the base image.
• Use the COPY command to copy the function code and runtime dependencies to
{LAMBDA_TASK_ROOT}, a Lambda-deﬁned environment variable.
• Set the CMD argument to the Lambda function handler.
Note that the example Dockerﬁle does not include a USER instruction. When you deploy a 
container image to Lambda, Lambda automatically deﬁnes a default Linux user with least-
Using an AWS base image
714

AWS Lambda
Developer Guide
privileged permissions. This is diﬀerent from standard Docker behavior which defaults to the
root user when no USER instruction is provided.
Example Dockerﬁle
FROM public.ecr.aws/lambda/ruby:3.2
# Copy Gemfile and Gemfile.lock
COPY Gemfile Gemfile.lock ${LAMBDA_TASK_ROOT}/
# Install Bundler and the specified gems
RUN gem install bundler:2.4.20 && \ 
    bundle config set --local path 'vendor/bundle' && \ 
    bundle install
# Copy function code
COPY lambda_function.rb ${LAMBDA_TASK_ROOT}/     
# Set the CMD to your handler (could also be done as a parameter override outside 
 of the Dockerfile)
CMD [ "lambda_function.LambdaFunction::Handler.process" ]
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
715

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
716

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
717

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
718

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
719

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
Install the Lambda runtime interface client for Ruby using the RubyGems.org package manager:
gem install aws_lambda_ric
You can also download the Ruby runtime interface client from GitHub.
The following example demonstrates how to build a container image for Ruby using a non-AWS 
base image. The example Dockerﬁle uses an oﬃcial Ruby base image. The Dockerﬁle includes the 
runtime interface client.
Prerequisites
To complete the steps in this section, you must have the following:
• AWS CLI version 2
• Docker (minimum version 25.0.0)
Using a non-AWS base image
720

AWS Lambda
Developer Guide
• The Docker buildx plugin.
• Ruby
Creating an image from an alternative base image
To create a container image for Ruby using an alternative base image
1.
Create a directory for the project, and then switch to that directory.
mkdir example
cd example
2.
Create a new ﬁle called Gemfile. This is where you list your application's required RubyGems 
packages. The AWS SDK for Ruby is available from RubyGems. You should choose speciﬁc AWS 
service gems to install. For example, to use the Ruby gem for Lambda, your Gemﬁle should 
look like this:
source 'https://rubygems.org'
gem 'aws-sdk-lambda'
Alternatively, the aws-sdk gem contains every available AWS service gem. This gem is very 
large. We recommend that you use it only if you depend on many AWS services.
3.
Install the dependencies speciﬁed in the Gemﬁle using bundle install.
bundle install
4.
Create a new ﬁle called lambda_function.rb. You can add the following sample function 
code to the ﬁle for testing, or use your own.
Example Ruby function
module LambdaFunction 
  class Handler 
    def self.process(event:,context:) 
      "Hello from Lambda!" 
    end 
  end
end
Using a non-AWS base image
721

AWS Lambda
Developer Guide
5.
Create a new Dockerﬁle. The following Dockerﬁle uses a Ruby base image instead of an AWS 
base image. The Dockerﬁle includes the runtime interface client for Ruby, which makes the 
image compatible with Lambda. Alternatively, you can add the runtime interface client to your 
application's Gemﬁle.
• Set the FROM property to the Ruby base image.
• Create a directory for the function code and an environment variable that points to that 
directory. In this example, the directory is /var/task, which mirrors the Lambda execution 
environment. However, you can choose any directory for the function code because the 
Dockerﬁle doesn't use an AWS base image.
• Set the ENTRYPOINT to the module that you want the Docker container to run when it 
starts. In this case, the module is the runtime interface client.
• Set the CMD argument to the Lambda function handler.
Note that the example Dockerﬁle does not include a USER instruction. When you deploy a 
container image to Lambda, Lambda automatically deﬁnes a default Linux user with least-
privileged permissions. This is diﬀerent from standard Docker behavior which defaults to the
root user when no USER instruction is provided.
Example Dockerﬁle
FROM ruby:2.7
# Install the runtime interface client for Ruby
RUN gem install aws_lambda_ric
# Add the runtime interface client to the PATH
ENV PATH="/usr/local/bundle/bin:${PATH}"
# Create a directory for the Lambda function
ENV LAMBDA_TASK_ROOT=/var/task
RUN mkdir -p ${LAMBDA_TASK_ROOT}
WORKDIR ${LAMBDA_TASK_ROOT}
# Copy Gemfile and Gemfile.lock
COPY Gemfile Gemfile.lock ${LAMBDA_TASK_ROOT}/
# Install Bundler and the specified gems
RUN gem install bundler:2.4.20 && \ 
Using a non-AWS base image
722

AWS Lambda
Developer Guide
    bundle config set --local path 'vendor/bundle' && \ 
    bundle install
# Copy function code
COPY lambda_function.rb ${LAMBDA_TASK_ROOT}/     
# Set runtime interface client as default command for the container runtime
ENTRYPOINT [ "aws_lambda_ric" ]
# Set the CMD to your handler (could also be done as a parameter override outside 
 of the Dockerfile)
CMD [ "lambda_function.LambdaFunction::Handler.process" ]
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
(Optional) Test the image locally
Use the runtime interface emulator to locally test the image. You can build the emulator into your 
image or use the following procedure to install it on your local machine.
To install and run the runtime interface emulator on your local machine
1.
From your project directory, run the following command to download the runtime interface 
emulator (x86-64 architecture) from GitHub and install it on your local machine.
Using a non-AWS base image
723

AWS Lambda
Developer Guide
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
• aws_lambda_ric lambda_function.LambdaFunction::Handler.process is the
ENTRYPOINT followed by the CMD from your Dockerﬁle.
Using a non-AWS base image
724

AWS Lambda
Developer Guide
Linux/macOS
docker run --platform linux/amd64 -d -v ~/.aws-lambda-rie:/aws-lambda -p 
 9000:8080 \ 
    --entrypoint /aws-lambda/aws-lambda-rie \ 
     docker-image:test \ 
         aws_lambda_ric lambda_function.LambdaFunction::Handler.process
PowerShell
docker run --platform linux/amd64 -d -v "$HOME\.aws-lambda-rie:/aws-lambda" -p 
 9000:8080 `
--entrypoint /aws-lambda/aws-lambda-rie `
docker-image:test ` 
     aws_lambda_ric lambda_function.LambdaFunction::Handler.process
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
725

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
726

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
727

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
728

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
729

AWS Lambda
Developer Guide
Working with layers for Ruby Lambda functions
Use Lambda layers to package code and dependencies that you want to reuse across multiple 
functions. Layers usually contain library dependencies, a custom runtime, or conﬁguration ﬁles. 
Creating a layer involves three general steps:
1. Package your layer content. This means creating a .zip ﬁle archive that contains the 
dependencies you want to use in your functions.
2. Create the layer in Lambda.
3. Add the layer to your functions.
This topic contains steps and guidance on how to properly package and create a Ruby Lambda 
layer with external library dependencies.
Topics
• Prerequisites
• Ruby layer compatibility with the Lambda runtime environment
• Layer paths for Ruby runtimes
• Packaging the layer content
• Creating the layer
• Adding the layer to your function
Prerequisites
To follow the steps in this section, you must have the following:
• Ruby 3.3, which is distributed with the gem package installer.
• AWS CLI version 2
Throughout this topic, we reference the layer-ruby sample application on the awsdocs GitHub 
repository. This application contains scripts that download the dependencies and generate the 
layers. The application also contains corresponding functions that use dependencies from the 
layers. After creating a layer, you can deploy and invoke the corresponding function to verify that 
everything works properly. Because you use the Ruby 3.3 runtime for the functions, the layers must 
also be compatible with Ruby 3.3.
Layers
730

AWS Lambda
Developer Guide
In the layer-ruby sample application, you package the tzinfo library into a Lambda layer. The
layer/ directory contains the scripts to generate the layer. The function/ directory contains a 
sample function to help test that the layer works. The majority of this tutorial walks through how 
to create and package this layer.
Ruby layer compatibility with the Lambda runtime environment
When you package code in a Ruby layer, you specify the Lambda runtime environments that the 
code is compatible with. To assess code compatibility with a runtime, consider what versions of 
Ruby, what operating systems, and what instruction set architectures the code is designed for.
Lambda Ruby runtimes specify their Ruby version and operating system. In this document, you use 
the Ruby 3.3 runtime, which is based on AL2023. For more information about runtime versions, 
see the section called “Supported runtimes”. When you create a Lambda function, you specify 
the instruction set architecture. In this document, you use the x86_64 architecture. For more 
information about architectures in Lambda, see the section called “Instruction sets (ARM/x86)”.
When you use code provided in a package, each package maintainer independently deﬁnes their 
compatibility. Most gems are written completely in Ruby, and are compatible with any runtime 
using a compatible Ruby language version.
Sometimes, gems use a Ruby feature called extensions to compile code or include precompiled 
code as part of their install process. If you depend on a gem with a native extension, you 
must assess operating system and instruction set architecture compatibility. To assess the 
compatibility between your gems and your Ruby runtime, you need to inspect your gems and their 
documentation. You can identify if your gem uses extensions by checking whether extensions
is deﬁned in its Gem speciﬁcation. Ruby identiﬁes the platform it is running on through the
RUBY_PLATFORM global constant. The Lambda Ruby runtime deﬁnes the platform as aarch64-
linux when running on the arm64 architecture, or x86_64-linux when running on the x86_64
architecture. There is no guaranteed way to check if a gem is compatible with these platforms, but 
some gems declare their supported platforms through the platform Gem speciﬁcation attribute.
Layer paths for Ruby runtimes
When you add a layer to a function, Lambda loads the layer content into the /opt directory of 
that execution environment. For each Lambda runtime, the PATH variable already includes speciﬁc 
folder paths within the /opt directory. To ensure that Lambda picks up your layer content, your 
layer .zip ﬁle should have its dependencies in one of the following folder paths:
Ruby layer compatibility with the Lambda runtime environment
731

AWS Lambda
Developer Guide
• ruby/gems/x, where x is the Ruby version on your runtime, such as 3.3.0.
• ruby/lib/
In this document, use the ruby/gems/x path. Lambda expects the contents of this directory to 
correspond to the structure of a Bundler install directory. Store your gem dependencies in the /
gems subdirectory of the layer path, alongside other metadata subdirectories. For example, the 
resulting layer .zip ﬁle that you create in this tutorial has the following directory structure:
layer_content.zip
# ruby 
    # gems 
        # 3.3.0 
            # gems 
                # tzinfo-2.0.6 
                # <other_dependencies> (i.e. dependencies of the tzinfo package) 
                # ... 
            # <metadata generated by bundle>
The tzinfo library is correctly located in the ruby/gems/3.3.0/ directory. This ensure that 
Lambda can locate the library during function invocations.
Packaging the layer content
In this example, you package the Ruby tzinfo library in a layer .zip ﬁle. Complete the following 
steps to install and package the layer content.
To install and package your layer content
1.
Clone the aws-lambda-developer-guide GitHub repo, which contains the sample code 
that you need in the sample-apps/layer-ruby directory.
git clone https://github.com/awsdocs/aws-lambda-developer-guide.git
2.
Navigate to the layer directory of the layer-ruby sample app. This directory contains the 
scripts that you use to create and package the layer properly.
cd aws-lambda-developer-guide/sample-apps/layer-ruby/layer
Packaging the layer content
732

AWS Lambda
Developer Guide
3.
Examine the Gemfile. This ﬁle deﬁnes the dependencies that you want to include in the layer, 
namely the tzinfo library. You can update this ﬁle to include any dependencies that you want 
to include in your own layer.
Example Gemﬁle
source "https://rubygems.org"
gem "tzinfo"
4.
Ensure that you have permissions to run both scripts.
chmod 744 1-install.sh && chmod 744 2-package.sh
5.
Run the 1-install.sh script using the following command:
./1-install.sh
This script conﬁgures bundler to install dependencies in your project directory. It then installs 
all required dependencies in the vendor/bundle/ directory.
Example 1-install.sh
bundle config set --local path 'vendor/bundle'
bundle install
6.
Run the 2-package.sh script using the following command:
./2-package.sh
This script copies the contents from the vendor/bundle directory into a new 
directory named ruby. It then zips the contents of the ruby directory into a ﬁle named
layer_content.zip. This is the .zip ﬁle for your layer. You can unzip the ﬁle and verify that 
it contains the correct ﬁle structure, as shown in the the section called “Layer paths for Ruby 
runtimes” section.
Example 2-package.sh
mkdir -p ruby/gems/3.3.0
cp -r vendor/bundle/ruby/3.3.0/* ruby/gems/3.3.0/
Packaging the layer content
733

AWS Lambda
Developer Guide
zip -r layer_content.zip ruby
Creating the layer
In this section, you take the layer_content.zip ﬁle that you generated in the previous section 
and upload it as a Lambda layer. You can upload a layer using the AWS Management Console or 
the Lambda API via the AWS Command Line Interface (AWS CLI). When you upload your layer .zip 
ﬁle, in the following PublishLayerVersion AWS CLI command, specify ruby3.3 as the compatible 
runtime and arm64 as the compatible architecture.
aws lambda publish-layer-version --layer-name ruby-requests-layer \ 
    --zip-file fileb://layer_content.zip \ 
    --compatible-runtimes ruby3.3 \ 
    --compatible-architectures "arm64"
From the response, note the LayerVersionArn, which looks like arn:aws:lambda:us-
east-1:123456789012:layer:ruby-requests-layer:1. You'll need this Amazon Resource 
Name (ARN) in the next step of this tutorial, when you add the layer to your function.
Adding the layer to your function
In this section, you deploy a sample Lambda function that uses the tzinfo library in its function 
code, then you attach the layer. To deploy the function, you need a the section called “Execution 
role (permissions for functions to access other resources)”. If you don't have an existing execution 
role, follow the steps in the collapsible section.
(Optional) Create an execution role
To create an execution role
1.
Open the roles page in the IAM console.
2.
Choose Create role.
3.
Create a role with the following properties.
• Trusted entity – Lambda.
• Permissions – AWSLambdaBasicExecutionRole.
• Role name – lambda-role.
Creating the layer
734

AWS Lambda
Developer Guide
The AWSLambdaBasicExecutionRole policy has the permissions that the function needs to 
write logs to CloudWatch Logs.
The Lambda function code imports the tzinfo library, then returns the status code and a localized 
date string.
require 'json'
require 'tzinfo'
def lambda_handler(event:, context:) 
    tz = TZInfo::Timezone.get('America/New_York') 
    { statusCode: 200, body: tz.to_local(Time.utc(2018, 2, 1, 12, 30, 0)) }
end
To deploy the Lambda function
1.
Navigate to the function/ directory. If you're currently in the layer/ directory, then run the 
following command:
cd ../function
2.
Create a .zip ﬁle deployment package using the following command:
zip my_deployment_package.zip lambda_function.rb
3.
Deploy the function. In the following AWS CLI command, replace the --role parameter with 
your execution role ARN:
aws lambda create-function --function-name ruby_function_with_layer \ 
    --runtime ruby3.3 \ 
    --architectures "arm64" \ 
    --handler lambda_function.lambda_handler \ 
    --role arn:aws:iam::123456789012:role/lambda-role \ 
    --zip-file fileb://my_deployment_package.zip
4.
Next, attach the layer to your function. In the following AWS CLI command, replace the --
layers parameter with the layer version ARN that you noted earlier:
aws lambda update-function-configuration --function-name ruby_function_with_layer \ 
Adding the layer to your function
735

AWS Lambda
Developer Guide
    --cli-binary-format raw-in-base64-out \ 
    --layers "arn:aws:lambda:us-east-1:123456789012:layer:ruby-requests-layer:1"
5.
Finally, try to invoke your function using the following AWS CLI command:
aws lambda invoke --function-name ruby_function_with_layer \ 
    --cli-binary-format raw-in-base64-out \ 
    --payload '{ "key": "value" }' response.json
You should see output that looks like this:
{ 
    "StatusCode": 200, 
    "ExecutedVersion": "$LATEST"
}
The output response.json ﬁle contains details about the response.
(Optional) Clean up your resources
You can now delete the resources that you created for this tutorial, unless you want to retain them. 
By deleting AWS resources that you're no longer using, you prevent unnecessary charges to your 
AWS account.
To delete the Lambda layer
1.
Open the Layers page of the Lambda console.
2.
Select the layer that you created.
3.
Choose Delete, then choose Delete again.
To delete the Lambda function
1.
Open the Functions page of the Lambda console.
2.
Select the function that you created.
3.
Choose Actions, Delete.
4.
Type confirm in the text input ﬁeld and choose Delete.
Adding the layer to your function
736

AWS Lambda
Developer Guide
Using the Lambda context object to retrieve Ruby function 
information
When Lambda runs your function, it passes a context object to the handler. This object provides 
methods and properties that provide information about the invocation, function, and execution 
environment.
Context methods
• get_remaining_time_in_millis – Returns the number of milliseconds left before the 
execution times out.
Context properties
• function_name – The name of the Lambda function.
• function_version – The version of the function.
• invoked_function_arn – The Amazon Resource Name (ARN) that's used to invoke the 
function. Indicates if the invoker speciﬁed a version number or alias.
• memory_limit_in_mb – The amount of memory that's allocated for the function.
• aws_request_id – The identiﬁer of the invocation request.
• log_group_name – The log group for the function.
• log_stream_name – The log stream for the function instance.
• deadline_ms– The date that the execution times out, in Unix time milliseconds.
• identity – (mobile apps) Information about the Amazon Cognito identity that authorized the 
request.
• client_context– (mobile apps) Client context that's provided to Lambda by the client 
application.
Context
737

AWS Lambda
Developer Guide
Log and monitor Ruby Lambda functions
AWS Lambda automatically monitors Lambda functions on your behalf and sends logs to Amazon 
CloudWatch. Your Lambda function comes with a CloudWatch Logs log group and a log stream 
for each instance of your function. The Lambda runtime environment sends details about each 
invocation to the log stream, and relays logs and other output from your function's code. For more 
information, see Sending Lambda function logs to CloudWatch Logs.
This page describes how to produce log output from your Lambda function's code, and access logs 
using the AWS Command Line Interface, the Lambda console, or the CloudWatch console.
Sections
• Creating a function that returns logs
• Viewing logs in the Lambda console
• Viewing logs in the CloudWatch console
• Viewing logs using the AWS Command Line Interface (AWS CLI)
• Deleting logs
• Working with the Ruby logger library
Creating a function that returns logs
To output logs from your function code, you can use puts statements, or any logging library that 
writes to stdout or stderr. The following example logs the values of environment variables and 
the event object.
Example lambda_function.rb
# lambda_function.rb
def handler(event:, context:) 
    puts "## ENVIRONMENT VARIABLES" 
    puts ENV.to_a 
    puts "## EVENT" 
    puts event.to_a
end
Logging
738

AWS Lambda
Developer Guide
Example log format
START RequestId: 8f507cfc-xmpl-4697-b07a-ac58fc914c95 Version: $LATEST
## ENVIRONMENT VARIABLES
environ({'AWS_LAMBDA_LOG_GROUP_NAME': '/aws/lambda/my-function', 
 'AWS_LAMBDA_LOG_STREAM_NAME': '2020/01/31/[$LATEST]3893xmpl7fac4485b47bb75b671a283c', 
 'AWS_LAMBDA_FUNCTION_NAME': 'my-function', ...})
## EVENT
{'key': 'value'}
END RequestId: 8f507cfc-xmpl-4697-b07a-ac58fc914c95
REPORT RequestId: 8f507cfc-xmpl-4697-b07a-ac58fc914c95  Duration: 15.74 ms  Billed 
 Duration: 16 ms Memory Size: 128 MB Max Memory Used: 56 MB  Init Duration: 130.49 ms
XRAY TraceId: 1-5e34a614-10bdxmplf1fb44f07bc535a1   SegmentId: 07f5xmpl2d1f6f85 
 Sampled: true    
The Ruby runtime logs the START, END, and REPORT lines for each invocation. The report line 
provides the following details.
REPORT line data ﬁelds
• RequestId – The unique request ID for the invocation.
• Duration – The amount of time that your function's handler method spent processing the event.
• Billed Duration – The amount of time billed for the invocation.
• Memory Size – The amount of memory allocated to the function.
• Max Memory Used – The amount of memory used by the function. When invocations share an 
execution environment, Lambda reports the maximum memory used across all invocations. This 
behavior might result in a higher than expected reported value.
• Init Duration – For the ﬁrst request served, the amount of time it took the runtime to load the 
function and run code outside of the handler method.
• XRAY TraceId – For traced requests, the AWS X-Ray trace ID.
• SegmentId – For traced requests, the X-Ray segment ID.
• Sampled – For traced requests, the sampling result.
For more detailed logs, use the the section called “Working with the Ruby logger library”.
Viewing logs in the Lambda console
You can use the Lambda console to view log output after you invoke a Lambda function.
Viewing logs in the Lambda console
739

AWS Lambda
Developer Guide
If your code can be tested from the embedded Code editor, you will ﬁnd logs in the execution 
results. When you use the console test feature to invoke a function, you'll ﬁnd Log output in the
Details section.
Viewing logs in the CloudWatch console
You can use the Amazon CloudWatch console to view logs for all Lambda function invocations.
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
Viewing logs in the CloudWatch console
740

AWS Lambda
Developer Guide
    "StatusCode": 200, 
    "LogResult": 
 "U1RBUlQgUmVxdWVzdElkOiA4N2QwNDRiOC1mMTU0LTExZTgtOGNkYS0yOTc0YzVlNGZiMjEgVmVyc2lvb...", 
    "ExecutedVersion": "$LATEST"
}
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
Viewing logs using the AWS Command Line Interface (AWS CLI)
741

AWS Lambda
Developer Guide
The cli-binary-format option is required if you're using AWS CLI version 2. To make this the default 
setting, run aws configure set cli-binary-format raw-in-base64-out. For more 
information, see AWS CLI supported global command line options in the AWS Command Line 
Interface User Guide for Version 2.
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
Viewing logs using the AWS Command Line Interface (AWS CLI)
742

AWS Lambda
Developer Guide
            "timestamp": 1559763003173, 
            "message": "2019-06-05T19:30:03.173Z\t4ce9340a-b765-490f-ad8a-02ab3415e2bf
\tINFO\tENVIRONMENT VARIABLES\r{\r  \"AWS_LAMBDA_FUNCTION_VERSION\": \"$LATEST\",
\r ...", 
            "ingestionTime": 1559763018353 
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
Working with the Ruby logger library
The Ruby logger library returns streamlined logs that are easily read. Use the logger utility to 
output detailed information, messages, and errors codes related to your function.
# lambda_function.rb
Deleting logs
743

AWS Lambda
Developer Guide
require 'logger'
def handler(event:, context:)  
  logger = Logger.new($stdout) 
  logger.info('## ENVIRONMENT VARIABLES') 
  logger.info(ENV.to_a) 
  logger.info('## EVENT') 
  logger.info(event) 
  event.to_a
end
The output from logger includes the log level, timestamp, and request ID.
START RequestId: 1c8df7d3-xmpl-46da-9778-518e6eca8125 Version: $LATEST
[INFO]  2020-01-31T22:12:58.534Z    1c8df7d3-xmpl-46da-9778-518e6eca8125    ## 
 ENVIRONMENT VARIABLES
[INFO]  2020-01-31T22:12:58.534Z    1c8df7d3-xmpl-46da-9778-518e6eca8125 
    environ({'AWS_LAMBDA_LOG_GROUP_NAME': '/aws/lambda/my-function', 
 'AWS_LAMBDA_LOG_STREAM_NAME': '2020/01/31/[$LATEST]1bbe51xmplb34a2788dbaa7433b0aa4d', 
 'AWS_LAMBDA_FUNCTION_NAME': 'my-function', ...})
[INFO]  2020-01-31T22:12:58.535Z    1c8df7d3-xmpl-46da-9778-518e6eca8125    ## EVENT
[INFO]  2020-01-31T22:12:58.535Z    1c8df7d3-xmpl-46da-9778-518e6eca8125    {'key': 
 'value'}
END RequestId: 1c8df7d3-xmpl-46da-9778-518e6eca8125
REPORT RequestId: 1c8df7d3-xmpl-46da-9778-518e6eca8125  Duration: 2.75 ms   Billed 
 Duration: 3 ms Memory Size: 128 MB Max Memory Used: 56 MB  Init Duration: 113.51 ms
XRAY TraceId: 1-5e34a66a-474xmpl7c2534a87870b4370   SegmentId: 073cxmpl3e442861 
 Sampled: true
Working with the Ruby logger library
744

AWS Lambda
Developer Guide
Instrumenting Ruby code in AWS Lambda
Lambda integrates with AWS X-Ray to enable you to trace, debug, and optimize Lambda 
applications. You can use X-Ray to trace a request as it traverses resources in your application, from 
the frontend API to storage and database on the backend. By simply adding the X-Ray SDK library 
to your build conﬁguration, you can record errors and latency for any call that your function makes 
to an AWS service.
After you've conﬁgured active tracing, you can observe speciﬁc requests through your application. 
The  X-Ray service graph shows information about your application and all its components. The 
following example shows an application with two functions. The primary function processes events 
and sometimes returns errors. The second function at the top processes errors that appear in the 
ﬁrst's log group and uses the AWS SDK to call X-Ray, Amazon Simple Storage Service (Amazon S3), 
and Amazon CloudWatch Logs.
To toggle active tracing on your Lambda function with the console, follow these steps:
To turn on active tracing
1.
Open the Functions page of the Lambda console.
2.
Choose a function.
3.
Choose Conﬁguration and then choose Monitoring and operations tools.
4.
Under Additional monitoring tools, choose Edit.
5.
Under CloudWatch Application Signals and AWS X-Ray, choose Enable for Lambda service 
traces.
Tracing
745

AWS Lambda
Developer Guide
6.
Choose Save.
Pricing
You can use X-Ray tracing for free each month up to a certain limit as part of the AWS 
Free Tier. Beyond that threshold, X-Ray charges for trace storage and retrieval. For more 
information, see AWS X-Ray pricing.
Your function needs permission to upload trace data to X-Ray. When you activate tracing in 
the Lambda console, Lambda adds the required permissions to your function's execution role. 
Otherwise, add the AWSXRayDaemonWriteAccess policy to the execution role.
X-Ray doesn't trace all requests to your application. X-Ray applies a sampling algorithm to ensure 
that tracing is eﬃcient, while still providing a representative sample of all requests. The sampling 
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
Tracing
746

AWS Lambda
Developer Guide
This example expands the AWS::Lambda::Function segment to show its three subsegments.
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
Tracing
747

AWS Lambda
Developer Guide
You can instrument your handler code to record metadata and trace downstream calls. To record 
detail about calls that your handler makes to other resources and services, use the X-Ray SDK for 
Ruby. To get the SDK, add the aws-xray-sdk package to your application's dependencies.
Example blank-ruby/function/Gemﬁle
# Gemfile
source 'https://rubygems.org'
gem 'aws-xray-sdk', '0.11.4'
gem 'aws-sdk-lambda', '1.39.0'
gem 'test-unit', '3.3.5'
To instrument AWS SDK clients, require the aws-xray-sdk/lambda module after creating a client 
in initialization code.
Example blank-ruby/function/lambda_function.rb – Tracing an AWS SDK client
# lambda_function.rb
require 'logger'
require 'json'
require 'aws-sdk-lambda'
$client = Aws::Lambda::Client.new()
$client.get_account_settings()
require 'aws-xray-sdk/lambda'
def lambda_handler(event:, context:) 
  logger = Logger.new($stdout) 
  ...
In X-Ray, a trace records information about a request that is processed by one or more services. 
Lambda records 2 segments per trace, which creates two nodes on the service graph. The following 
image highlights these two nodes:
Tracing
748

AWS Lambda
Developer Guide
The ﬁrst node on the left represents the Lambda service, which receives the invocation request. 
The second node represents your speciﬁc Lambda function. The following example shows a trace 
with these two segments. Both are named my-function, but one has an origin of AWS::Lambda
and the other has an origin of AWS::Lambda::Function. If the AWS::Lambda segment shows an 
error, the Lambda service had an issue. If the AWS::Lambda::Function segment shows an error, 
your function had an issue.
This example expands the AWS::Lambda::Function segment to show its three subsegments.
Note
AWS is currently implementing changes to the Lambda service. Due to these changes, you 
may see minor diﬀerences between the structure and content of system log messages and 
trace segments emitted by diﬀerent Lambda functions in your AWS account.
The example trace shown here illustrates the old-style function segment. The diﬀerences 
between the old- and new-style segments are described in the following paragraphs.
Tracing
749

AWS Lambda
Developer Guide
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
annotations and metadata. For more information, see The X-Ray SDK for Ruby in the AWS X-Ray 
Developer Guide.
Sections
• Enabling active tracing with the Lambda API
• Enabling active tracing with AWS CloudFormation
• Storing runtime dependencies in a layer
Enabling active tracing with the Lambda API
To manage tracing conﬁguration with the AWS CLI or AWS SDK, use the following API operations:
• UpdateFunctionConﬁguration
• GetFunctionConﬁguration
• CreateFunction
The following example AWS CLI command enables active tracing on a function named my-
function.
Enabling active tracing with the Lambda API
750

AWS Lambda
Developer Guide
aws lambda update-function-configuration --function-name my-function \
--tracing-config Mode=Active
Tracing mode is part of the version-speciﬁc conﬁguration when you publish a version of your 
function. You can't change the tracing mode on a published version.
Enabling active tracing with AWS CloudFormation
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
For an AWS Serverless Application Model (AWS SAM) AWS::Serverless::Function resource, 
use the Tracing property.
Example template.yml – Tracing conﬁguration
Resources: 
  function: 
    Type: AWS::Serverless::Function
    Properties: 
       Tracing: Active
      ...
Storing runtime dependencies in a layer
If you use the X-Ray SDK to instrument AWS SDK clients your function code, your deployment 
package can become quite large. To avoid uploading runtime dependencies every time you update 
your function code, package the X-Ray SDK in a Lambda layer.
The following example shows an AWS::Serverless::LayerVersion resource that stores X-Ray 
SDK for Ruby.
Enabling active tracing with AWS CloudFormation
751

AWS Lambda
Developer Guide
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
      LayerName: blank-ruby-lib 
      Description: Dependencies for the blank-ruby sample app. 
      ContentUri: lib/. 
      CompatibleRuntimes: 
        - ruby2.5
With this conﬁguration, you update the library layer only if you change your runtime dependencies. 
Since the function deployment package contains only your code, this can help reduce upload times.
Creating a layer for dependencies requires build changes to generate the layer archive prior to 
deployment. For a working example, see the blank-ruby sample application.
Storing runtime dependencies in a layer
752