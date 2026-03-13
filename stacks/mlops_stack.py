from aws_cdk import (
    Stack, aws_s3 as s3, aws_lambda as lambda_,
    aws_stepfunctions as sfn,
    aws_stepfunctions_tasks as tasks,
    aws_iam as iam, RemovalPolicy, Duration, CfnOutput
)
from constructs import Construct
import os

class MLOpsStack(Stack):
    def __init__(self, scope, id, **kwargs):
        super().__init__(scope, id, **kwargs)

        # S3 Bucket
        bucket = s3.Bucket(self, 'DatasetBucket',
                           versioned=True,
                           removal_policy=RemovalPolicy.DESTROY,
                           auto_delete_objects=True)

        # IAM Role for SageMaker
        sagemaker_role = iam.Role(self, 'SageMakerExecutionRole',
                                  assumed_by=iam.ServicePrincipal('sagemaker.amazonaws.com'),
                                  managed_policies=[
                                      iam.ManagedPolicy.from_aws_managed_policy_name('AmazonS3FullAccess'),
                                      iam.ManagedPolicy.from_aws_managed_policy_name('CloudWatchLogsFullAccess')
                                  ])

        # Trigger Lambda
        trigger_lambda = lambda_.Function(self, 'TriggerLambda',
                                          runtime=lambda_.Runtime.PYTHON_3_9,
                                          handler='index.handler',
                                          code=lambda_.Code.from_asset(os.path.join(os.getcwd(), 'lambda')),
                                          environment={'BUCKET_NAME': bucket.bucket_name})

        bucket.grant_read(trigger_lambda)

        # TODO: Define Step Functions chain for training → endpoint → test → cleanup
        # (You can copy chain from manual above)
        # Example: training_step = tasks.SageMakerCreateTrainingJob(...)

        # Output
        CfnOutput(self, 'BucketName', value=bucket.bucket_name)