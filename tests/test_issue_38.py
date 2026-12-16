# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import unittest
import warnings

import deprecation


class TestDeprecatedWithoutArguments(unittest.TestCase):

    def test_bare_decorator_on_function(self):
        @deprecation.deprecated
        def fn(items):
            """docstring"""
            return len(items)

        self.assertEqual(fn.__doc__, "docstring\n\n.. deprecated::")

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            self.assertEqual(fn([1, 2, 3]), 3)

        self.assertEqual(len(caught_warnings), 1)
        self.assertEqual(caught_warnings[0].category,
                         deprecation.DeprecatedWarning)
        self.assertEqual(str(caught_warnings[0].message), "fn is deprecated")

    def test_bare_decorator_on_method(self):
        class Sample(object):
            @deprecation.deprecated
            def method(self):
                """method docstring"""
                return "ok"

        self.assertEqual(Sample.method.__doc__,
                         "method docstring\n\n.. deprecated::")

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            self.assertEqual(Sample().method(), "ok")

        self.assertEqual(len(caught_warnings), 1)
        self.assertEqual(caught_warnings[0].category,
                         deprecation.DeprecatedWarning)
        self.assertEqual(str(caught_warnings[0].message),
                         "method is deprecated")

    def test_bare_decorator_with_callable_and_other_args_still_invalid(self):
        def helper():
            pass

        with self.assertRaises((TypeError, ValueError)):
            deprecation.deprecated(helper, removed_in="2.0",
                                   current_version="1.0")
