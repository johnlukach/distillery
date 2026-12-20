import unittest

from aws_cdk import App, Environment
from aws_cdk.assertions import Match, Template

from distillery.distillery_stack import DistilleryStack


class RunnerTests(unittest.TestCase):
    def test_github_actions_runner_uses_existing_connection(self):
        stack = DistilleryStack(
            App(), 'TestStack',
            env=Environment(account='123456789012', region='us-east-2'),
        )
        template = Template.from_stack(stack)
        template.has_resource_properties('AWS::CodeBuild::Project', {
            'Name': 'distillery',
            'Source': {
                'Type': 'GITHUB',
                'Location': 'https://github.com/johnlukach/distillery.git',
                'Auth': {
                    'Type': 'CODECONNECTIONS',
                    'Resource': {'Ref': 'GitHubConnectionArn'},
                },
            },
            'Triggers': {
                'Webhook': True,
                'FilterGroups': [[{'Type': 'EVENT', 'Pattern': 'WORKFLOW_JOB_QUEUED'}]],
            },
        })
        template.has_resource_properties('AWS::IAM::Role', {
            'AssumeRolePolicyDocument': {
                'Statement': Match.array_with([Match.object_like({
                    'Principal': {'Service': 'codebuild.amazonaws.com'},
                })]),
            },
            'Policies': Match.array_with([Match.object_like({
                'PolicyDocument': {
                    'Statement': [{
                        'Effect': 'Allow',
                        'Action': [
                            'codeconnections:GetConnection',
                            'codeconnections:GetConnectionToken',
                            'codeconnections:UseConnection',
                        ],
                        'Resource': {'Ref': 'GitHubConnectionArn'},
                    }],
                },
            })]),
        })


if __name__ == '__main__':
    unittest.main()
