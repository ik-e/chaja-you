"""Offline CloudFront/S3/OAC candidate; no deployment is performed here."""

from aws_cdk import CfnOutput, CfnParameter, Fn, RemovalPolicy, Stack
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_iam as iam
from aws_cdk import aws_s3 as s3
from constructs import Construct

_DYNAMIC_PATHS = (
    "/auth/*",
    "/account",
    "/account/*",
    "/lessons",
    "/lessons/*",
    "/platforms",
    "/preparations",
    "/external-targets/*",
    "/executions",
    "/works/*",
    "/imports",
    "/materials/*",
    "/viewer/*",
    "/health",
    "/ready",
)
_CACHE_DISABLED = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad"
_ALL_VIEWER_EXCEPT_HOST = "b689b0a8-53d0-40ab-baf2-68738e2966ac"


class CellIngressStack(Stack):
    """S3 private static origin and CloudFront viewer/origin route candidate.

    The custom origin header is a NoEcho parameter because CloudFormation's
    SSM SecureString dynamic reference is not supported for CloudFront
    distribution properties. The value remains sensitive in CloudFront's
    distribution configuration and access to read/update that configuration
    must be restricted before deployment.
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        origin_domain = Fn.import_value("DevCell01Data-OriginHostname")
        origin_secret = CfnParameter(
            self,
            "OriginHeaderSecret",
            type="String",
            no_echo=True,
            min_length=43,
            max_length=43,
            allowed_pattern=r"[A-Za-z0-9_-]{43}",
        )

        self.static_bucket = s3.Bucket(
            self,
            "WebAssets",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            versioned=True,
            removal_policy=RemovalPolicy.RETAIN,
        )
        self.origin_access_control = cloudfront.CfnOriginAccessControl(
            self,
            "WebAssetsOac",
            origin_access_control_config=cloudfront.CfnOriginAccessControl.OriginAccessControlConfigProperty(
                name="chaja-you-cell01-web-assets",
                origin_access_control_origin_type="s3",
                signing_behavior="always",
                signing_protocol="sigv4",
            ),
        )
        login_route = cloudfront.CfnFunction(
            self,
            "LoginStaticRoute",
            name="chaja-you-cell01-dev-login-route",
            auto_publish=True,
            function_config=cloudfront.CfnFunction.FunctionConfigProperty(
                comment="Map the Google login callback error path to its static page",
                runtime="cloudfront-js-1.0",
            ),
            function_code=(
                "function handler(event) { var request = event.request; "
                "if (request.uri === '/login' || request.uri === '/login/') request.uri = '/login/index.html'; "
                "return request; }"
            ),
        )

        api_origin_id = "trusted-caddy-origin"
        self.distribution = cloudfront.CfnDistribution(
            self,
            "Distribution",
            distribution_config=cloudfront.CfnDistribution.DistributionConfigProperty(
                enabled=True,
                comment="Chaja-you Cell01 candidate; HTTPS viewer and trusted Caddy origin",
                default_root_object="index.html",
                price_class="PriceClass_100",
                origins=[
                    cloudfront.CfnDistribution.OriginProperty(
                        id="private-static-assets",
                        domain_name=self.static_bucket.bucket_regional_domain_name,
                        s3_origin_config=cloudfront.CfnDistribution.S3OriginConfigProperty(
                            origin_access_identity=""
                        ),
                        origin_access_control_id=self.origin_access_control.attr_id,
                    ),
                    cloudfront.CfnDistribution.OriginProperty(
                        id=api_origin_id,
                        domain_name=origin_domain,
                        origin_path="",
                        custom_origin_config=cloudfront.CfnDistribution.CustomOriginConfigProperty(
                            http_port=80,
                            https_port=443,
                            origin_protocol_policy="https-only",
                            origin_ssl_protocols=["TLSv1.2"],
                        ),
                        origin_custom_headers=[
                            cloudfront.CfnDistribution.OriginCustomHeaderProperty(
                                header_name="X-Chaja-Origin-Secret",
                                header_value=origin_secret.value_as_string,
                            )
                        ],
                    ),
                ],
                default_cache_behavior=cloudfront.CfnDistribution.DefaultCacheBehaviorProperty(
                    target_origin_id="private-static-assets",
                    viewer_protocol_policy="redirect-to-https",
                    allowed_methods=["GET", "HEAD"],
                    cached_methods=["GET", "HEAD"],
                    cache_policy_id="658327ea-f89d-4fab-a63d-7e88639e58f6",
                    compress=True,
                    function_associations=[
                        cloudfront.CfnDistribution.FunctionAssociationProperty(
                            event_type="viewer-request",
                            function_arn=login_route.attr_function_arn,
                        )
                    ],
                ),
                cache_behaviors=[
                    cloudfront.CfnDistribution.CacheBehaviorProperty(
                        path_pattern=path,
                        target_origin_id=api_origin_id,
                        viewer_protocol_policy="https-only",
                        allowed_methods=[
                            "DELETE",
                            "GET",
                            "HEAD",
                            "OPTIONS",
                            "PATCH",
                            "POST",
                            "PUT",
                        ],
                        cached_methods=["GET", "HEAD"],
                        cache_policy_id=_CACHE_DISABLED,
                        origin_request_policy_id=_ALL_VIEWER_EXCEPT_HOST,
                        compress=True,
                    )
                    for path in _DYNAMIC_PATHS
                ],
                viewer_certificate=cloudfront.CfnDistribution.ViewerCertificateProperty(
                    cloud_front_default_certificate=True
                ),
            ),
        )

        self.static_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                sid="AllowOnlyThisCloudFrontDistribution",
                principals=[iam.ServicePrincipal("cloudfront.amazonaws.com")],
                actions=["s3:GetObject"],
                resources=[self.static_bucket.arn_for_objects("*")],
                conditions={
                    "StringEquals": {
                        "AWS:SourceArn": self.format_arn(
                            service="cloudfront",
                            region="",
                            resource="distribution",
                            resource_name=self.distribution.ref,
                        )
                    }
                },
            )
        )
        self.static_bucket.policy.node.default_child.add_resource_dependency(self.distribution)
        CfnOutput(self, "DistributionDomainName", value=self.distribution.attr_domain_name)
        CfnOutput(self, "DistributionId", value=self.distribution.ref)
        CfnOutput(
            self,
            "DistributionArn",
            value=self.format_arn(
                service="cloudfront", region="", resource="distribution", resource_name=self.distribution.ref
            ),
            export_name="DevCell01Ingress-DistributionArn",
        )
        CfnOutput(self, "WebAssetsBucketName", value=self.static_bucket.bucket_name)
        CfnOutput(
            self,
            "WebAssetsBucketArn",
            value=self.static_bucket.bucket_arn,
            export_name="DevCell01Ingress-WebAssetsBucketArn",
        )
