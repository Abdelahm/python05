##BUILT-IN FUNCTIONS

# all(), any(), bin(), id(),sum(), round(), range(), print(), abs(), pow(), min(), max(), slice

# z = [1, 2, 3, 4, "w"]

""" all() --all has to be True """
# if all(z):
#     print("All Elements are True")
# else:
#     print ("something is not True")
""" any() atleast one element is not True """
# z = [1, 2, 3, 4, ""]

# if any(z):
#     print("atleast an element is True")
# else:
#     print ("nothing is True")
""" bin -- return the binary -- """
# print(bin(27))
# 16 8 4 2 1
# 1  1 0 1 1
""" id --to print the id of a variable--"""
# a = 1
# b = 2
# print(id(a)); print(id(b))
""" sum(iterable, start)"""
# a = (1,2,3,4)
# print(sum(a))
""" round -- number and a number of digits"""
# a = (1,2,3,4, 3.5, 3.004, 3.45234)
# print(round(sum(a), 2))
""" range(start, end, step) """
# print(list(range(10))) #returning alist of range
""" print()"""
# print("Hello Aboud")
# print("Hello","Aboud") # when u use ',' it means that ur printing a message after message :: def seperator will be a space
# print("Hello","Aboud", "D", "K", "",sep="@big@") #sep by default is a space and we can change that
# print("1st line", end=" hi you \n")
# print("2nd line")
""" abs() --absloute value """
# print(abs(-10346523546250))
""" pow(base, exp, mod) --"""
# print(pow(2, 5, 10))

""" min(items or iterators or max())"""
# print(min(1, 45 ,20, -50, -4))
"""slice (start, end, step)"""
# lst = ["hi", " World", 14, "d"]
# print(lst[2:5])

""" Map """