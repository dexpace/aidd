#!/usr/bin/env bash
git grep -nE '^ *except( (asyncio\.CancelledError|BaseException)( as [a-z]+)?)?:' -- '*.py' ':!test_*.py' ':!*_test.py' ':!tests/*'
