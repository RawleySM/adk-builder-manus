# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
ADK Agent Builder - Agents Package

This package contains all the specialized agents used by the ADK Agent Builder:
- design_agent: Generates pseudocode and flowcharts
- callbacks_agent: Expert in callback implementations
- memory_agent: Expert in session and memory management
- best_practices_agent: Reviews code for best practices
- evaluation_agent: Generates test cases and evaluation criteria
- code_generator_agent: Generates final implementation code
"""

from .design_agent import design_agent
from .callbacks_agent import callbacks_agent
from .memory_agent import memory_agent
from .best_practices_agent import best_practices_agent
from .evaluation_agent import evaluation_agent
from .code_generator_agent import code_generator_agent

__all__ = [
    "design_agent",
    "callbacks_agent",
    "memory_agent",
    "best_practices_agent",
    "evaluation_agent",
    "code_generator_agent",
]
