#!/usr/bin/env python3
import aws_cdk as cdk
from memory_quest.memory_quest_stack import MemoryQuestStack

app = cdk.App()
MemoryQuestStack(app, "MemoryQuestStack")
app.synth()
