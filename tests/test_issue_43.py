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


class TestDeprecatedClassInheritance(unittest.TestCase):

    def test_subclass_of_deprecated_class(self):
        @deprecation.deprecated(deprecated_in="1.0", removed_in="2.0",
                                current_version="1.5")
        class Base(object):
            """Base class."""
            kind = "base"

            def __init__(self, value):
                self.value = value

        class Child(Base):
            def __init__(self, value, extra):
                super(Child, self).__init__(value)
                self.extra = extra

        self.assertTrue(issubclass(Child, Base))
        self.assertIn(".. deprecated:: 1.0", Base.__doc__)

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            obj = Child(10, 20)

        self.assertIsInstance(obj, Base)
        self.assertIsInstance(obj, Child)
        self.assertEqual((obj.value, obj.extra, obj.kind), (10, 20, "base"))
        self.assertEqual(len(caught_warnings), 1)
        self.assertEqual(caught_warnings[0].category,
                         deprecation.DeprecatedWarning)
        self.assertIn("Base is deprecated as of 1.0",
                      str(caught_warnings[0].message))

    def test_both_base_and_subclass_deprecated(self):
        class GrandBase(object):
            def greet(self):
                return "hello"

        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class Base(GrandBase):
            def greet(self):
                return super(Base, self).greet() + " base"

        @deprecation.deprecated(deprecated_in="1.2", current_version="1.5")
        class Child(Base):
            def greet(self):
                return super(Child, self).greet() + " child"

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            obj = Child()

        self.assertEqual(obj.greet(), "hello base child")
        self.assertEqual(len(caught_warnings), 2)
        messages = [str(w.message) for w in caught_warnings]
        self.assertIn("Child is deprecated as of 1.2.", messages)
        self.assertIn("Base is deprecated as of 1.0.", messages)

        with warnings.catch_warnings(record=True) as base_warnings:
            warnings.simplefilter("always")
            base_obj = Base()

        self.assertEqual(base_obj.greet(), "hello base")
        self.assertEqual(len(base_warnings), 1)
        self.assertEqual(str(base_warnings[0].message),
                         "Base is deprecated as of 1.0.")

    def test_subclass_overriding_init_without_super(self):
        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class Base(object):
            pass

        class Child(Base):
            def __init__(self, x):
                self.x = x

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            obj = Child(5)

        self.assertEqual(obj.x, 5)
        self.assertEqual(len(caught_warnings), 1)
        self.assertIn("Base is deprecated", str(caught_warnings[0].message))

        with self.assertRaises(TypeError):
            with warnings.catch_warnings(record=True):
                warnings.simplefilter("always")
                Base(1)

    def test_class_with_custom_new_and_subclass(self):
        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class BaseTuple(tuple):
            pass

        @deprecation.deprecated(deprecated_in="1.2", current_version="1.5")
        class SubTuple(BaseTuple):
            pass

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            val = SubTuple([1, 2, 3])

        self.assertEqual(val, (1, 2, 3))
        self.assertIsInstance(val, BaseTuple)
        self.assertEqual(len(caught_warnings), 2)

    def test_future_deprecated_class_allows_subclassing(self):
        @deprecation.deprecated(deprecated_in="2.0", current_version="1.0")
        class Base(object):
            pass

        class Child(Base):
            pass

        with warnings.catch_warnings(record=True):
            warnings.simplefilter("error")
            obj = Child()

        self.assertIsInstance(obj, Base)

    def test_fail_if_not_removed_catches_unsupported_base(self):
        @deprecation.deprecated(deprecated_in="1.0", removed_in="2.0",
                                current_version="2.0")
        class Base(object):
            pass

        class Child(Base):
            pass

        @deprecation.fail_if_not_removed
        def create_child():
            return Child()

        with self.assertRaises(AssertionError):
            create_child()

    def test_multiple_inheritance_preserves_mro_new(self):
        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class DeprecatedMixin(object):
            def marker(self):
                return "mixin"

        class MixedTuple(DeprecatedMixin, tuple):
            pass

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            val = MixedTuple([1, 2, 3])

        self.assertEqual(val, (1, 2, 3))
        self.assertEqual(val.marker(), "mixin")
        self.assertEqual(len(caught_warnings), 1)
        self.assertIn("DeprecatedMixin is deprecated",
                      str(caught_warnings[0].message))

    def test_multiple_deprecated_bases_all_warn(self):
        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class BaseA(object):
            pass

        @deprecation.deprecated(deprecated_in="1.1", current_version="1.5")
        class BaseB(object):
            pass

        class Child(BaseA, BaseB):
            pass

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            obj = Child()

        self.assertIsInstance(obj, BaseA)
        self.assertIsInstance(obj, BaseB)
        messages = [str(w.message) for w in caught_warnings]
        self.assertEqual(len(messages), 2)
        self.assertIn("BaseA is deprecated as of 1.0.", messages)
        self.assertIn("BaseB is deprecated as of 1.1.", messages)

    def test_deprecated_class_with_own_new_and_subclass(self):
        @deprecation.deprecated(deprecated_in="1.0", current_version="1.5")
        class Base(object):
            def __new__(cls, value):
                inst = super(Base, cls).__new__(cls)
                inst.value = value
                return inst

        @deprecation.deprecated(deprecated_in="1.2", current_version="1.5")
        class Child(Base):
            def __new__(cls, value, extra):
                inst = super(Child, cls).__new__(cls, value)
                inst.extra = extra
                return inst

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            obj = Child(10, 20)

        self.assertEqual((obj.value, obj.extra), (10, 20))
        messages = [str(w.message) for w in caught_warnings]
        self.assertEqual(len(messages), 2)
        self.assertIn("Child is deprecated as of 1.2.", messages)
        self.assertIn("Base is deprecated as of 1.0.", messages)
