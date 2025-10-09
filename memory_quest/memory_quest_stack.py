from aws_cdk import (
    Stack,
    CfnOutput,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    aws_dynamodb as ddb,
    aws_s3 as s3,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_s3_deployment as s3deploy,
    RemovalPolicy,
)
from constructs import Construct

class MemoryQuestStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # DynamoDB Table
        table = ddb.Table(
            self, "MemoryQuestTable",
            partition_key={"name": "PK", "type": ddb.AttributeType.STRING},
            sort_key={"name": "SK", "type": ddb.AttributeType.STRING},
            removal_policy=RemovalPolicy.DESTROY
        )

        # S3 Bucket for rewards
        bucket = s3.Bucket(
            self, "MemoryQuestRewards",
            versioned=True,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # Common Lambda config
        lambda_common = dict(
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="index.lambda_handler",
            environment={
                "TABLE_NAME": table.table_name,
                "BUCKET_NAME": bucket.bucket_name
            }
        )

        # Lambda functions
        create_quest = _lambda.Function(
            self, "CreateQuestFunction",
            code=_lambda.Code.from_asset("memory_quest/lambdas/create_quest"),
            **lambda_common
        )

        get_clue = _lambda.Function(
            self, "GetClueFunction",
            code=_lambda.Code.from_asset("memory_quest/lambdas/get_clue"),
            **lambda_common
        )

        submit_answer = _lambda.Function(
            self, "SubmitAnswerFunction",
            code=_lambda.Code.from_asset("memory_quest/lambdas/submit_answer"),
            **lambda_common
        )

        get_reward = _lambda.Function(
            self, "GetRewardFunction",
            code=_lambda.Code.from_asset("memory_quest/lambdas/get_reward"),
            **lambda_common
        )

        get_completed_quests = _lambda.Function(
            self, "GetCompletedQuestsFunction",
            code=_lambda.Code.from_asset("memory_quest/lambdas/get_completed_quests"),
            **lambda_common
        )

        # Permissions
        for fn in [create_quest, get_clue, submit_answer, get_reward, get_completed_quests]:
            table.grant_read_write_data(fn)
            bucket.grant_read(fn)

        # API Gateway
        api = apigw.RestApi(self, "MemoryQuestAPI",
                            rest_api_name="Memory Quest Service",
                            default_cors_preflight_options=apigw.CorsOptions(
                                allow_origins=apigw.Cors.ALL_ORIGINS,
                                allow_methods=apigw.Cors.ALL_METHODS,
                                allow_headers=["Content-Type", "X-Amz-Date", "Authorization", "X-Api-Key", "X-Amz-Security-Token"]
                            ))

        quests = api.root.add_resource("quests")
        quests.add_method("POST", apigw.LambdaIntegration(create_quest),
                         api_key_required=False)

        clue = api.root.add_resource("clue")
        clue.add_method("GET", apigw.LambdaIntegration(get_clue),
                       api_key_required=False)
        clue.add_method("POST", apigw.LambdaIntegration(submit_answer),
                        api_key_required=False)

        reward = api.root.add_resource("reward")
        reward.add_method("GET", apigw.LambdaIntegration(get_reward),
                          api_key_required=False)

        completed_quests = api.root.add_resource("completed-quests")
        completed_quests.add_method("GET", apigw.LambdaIntegration(get_completed_quests),
                                    api_key_required=False)

        # S3 Bucket for React App
        website_bucket = s3.Bucket(
            self, "MemoryQuestWebsite",
            website_index_document="index.html",
            website_error_document="index.html",  # SPA routing
            public_read_access=True,
            block_public_access=s3.BlockPublicAccess(
                block_public_acls=False,
                block_public_policy=False,
                ignore_public_acls=False,
                restrict_public_buckets=False
            ),
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # CloudFront Distribution
        distribution = cloudfront.Distribution(
            self, "MemoryQuestDistribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(website_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                cache_policy=cloudfront.CachePolicy.CACHING_OPTIMIZED,
            ),
            additional_behaviors={
                "/api/*": cloudfront.BehaviorOptions(
                    origin=origins.RestApiOrigin(api),
                    viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                    cache_policy=cloudfront.CachePolicy.CACHING_DISABLED,
                    origin_request_policy=cloudfront.OriginRequestPolicy.ALL_VIEWER,
                )
            },
            error_responses=[
                cloudfront.ErrorResponse(
                    http_status=404,
                    response_http_status=200,
                    response_page_path="/index.html"
                ),
                cloudfront.ErrorResponse(
                    http_status=403,
                    response_http_status=200,
                    response_page_path="/index.html"
                )
            ]
        )

        # Deploy React app to S3
        s3deploy.BucketDeployment(
            self, "DeployWebsite",
            sources=[s3deploy.Source.asset("./ui/build")],
            destination_bucket=website_bucket,
            distribution=distribution,
            distribution_paths=["/*"]
        )

        # Outputs
        CfnOutput(self, "ApiUrl", value=api.url)
        CfnOutput(self, "WebsiteUrl", value=f"https://{distribution.distribution_domain_name}")
        CfnOutput(self, "CloudFrontDistributionId", value=distribution.distribution_id)
