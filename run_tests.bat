@echo off
echo Test 1: simple dict
py conf2yaml.py < test1.conf

echo.
echo Test 2: nesting
py conf2yaml.py < test2.conf

echo.
echo Test 3: expressions
py conf2yaml.py < test3.conf

echo.
echo Test 4: error - undefined constant
py conf2yaml.py < error1.conf

echo.
echo Example 1: server
py conf2yaml.py < exemple1.conf

echo.
echo Example 2: math
py conf2yaml.py < exemple2.conf