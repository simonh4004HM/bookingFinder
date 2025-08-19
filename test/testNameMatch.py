import unittest
import pdb
import time
from modules.nameMatch import nameMatch

# run from shell using python -m unittest test/testNameMatch.py
print("running testNameMatch.py")

testCase = 0; testPass = 0; testCaseNumber = 0;

testCaseExecute = [
  False,  # 0: 
  True, 	# 1:  exact substring nameMatch
  True, 	# 2:  no exact substring match ie Smith vs Smythsonian
  True, 	# 3:  exact match on last element of list ie white  
  False, 	# 4:  
  False, 	# 5:  
  False, 	# 6:  
  True, 	# 7:  
  ]    


# 0:  create instance of class
if testCaseExecute[testCaseNumber] :
  print("")
  # testCase += 1; localTestPass = 0; res = "fail"



# 1: exact substring nameMatch 
testCaseNumber += 1
if testCaseExecute[testCaseNumber] :
  testCase += 1; localTestPass = 0; res = "fail"

  names = ['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'Smythsonian.Fred', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew', 'White. space.Ms']
  result = nameMatch("Morris", names)
  print (f"result:{result}")
  # breakpoint()
  
  if len(result['subStringMatches']) == 1 and result['subStringMatches'][0]['leadName'] == 'Morrison.DEREK.Mr' and result['subStringMatches'][0]['originalPsn'] == 0:
    res = "pass"; localTestPass += 1;
  print(f"Test {testCaseNumber}: exact substring nameMatch ==> {res} \n")

  if localTestPass == 1: testPass += 1;

testCaseNumber += 1
# 2:  no exact substring match ie Smith vs Smythsonian
if testCaseExecute[testCaseNumber] :
  testCase += 1; localTestPass = 0; res = "fail"

  names = ['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'Smythsonian.Fred', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew', 'White. space.Ms']
  result = nameMatch("Smith", names)
  # print (f"result:{result}")
  # breakpoint()

namesPsn = result['fuzzyMatchesMaxPsn']
name = result['fuzzyMatches'][namesPsn]['leadName']
score = result['fuzzyMatches'][namesPsn]['score']
if len(result['subStringMatches']) == 0 and namesPsn == 2 and name == 'Smythsonian.Fred' and score == 80.0:
  res = "pass"; localTestPass += 1;
print(f"Test {testCaseNumber}: no exact substring match ie Smith vs Smythsonian res.fuzzyMatchesMaxPsn:{namesPsn}, res.name:{name}, score:{score} ==> {res} \n")

if localTestPass == 1: testPass += 1;

testCaseNumber += 1
# 3: exact match on last element of list ie white, note lower case 'w'
if testCaseExecute[testCaseNumber] :
  testCase += 1; localTestPass = 0; res = "fail"

  names = ['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'Smythsonian.Fred', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew', 'White. space.Ms']
  result = nameMatch("white", names)
  print (f"result:{result}")
  # breakpoint()

if len(result['subStringMatches']) == 1 and result['subStringMatches'][0]['leadName'] == 'White. space.Ms' and result['subStringMatches'][0]['originalPsn'] == 5:
  res = "pass"; localTestPass += 1;
print(f"Test {testCaseNumber}: exact match on last element of list res.name:{result['subStringMatches'][0]['leadName']} ==> {res} \n")

if localTestPass == 1: testPass += 1;

print(f"\nTest: Exit testNameMatch.py run:{testCase}, passes:{testPass}")