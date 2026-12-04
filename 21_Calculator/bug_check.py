def add_item(item, shopping_list=[]):
    shopping_list.append(item)
    return shopping_list

# First call works as expected
print(add_item("apples"))   # Output: ['apples']

# Second call unexpectedly retains data from the first call!
print(add_item("bananas"))  # Output: ['apples', 'bananas']

# Fix: Use None as the default value and initialize the list inside the function
def add_item_fixed(item, shopping_list=None):
    if shopping_list is None:
        shopping_list = []
    shopping_list.append(item)
    return shopping_list


# Gotcha: Late binding closures in loops
# All lambdas capture the same variable `i`, not its value at creation time.
def bad_lambdas():
    funcs = []
    for i in range(3):
        funcs.append(lambda: i)
    return funcs


def good_lambdas():
    funcs = []
    for i in range(3):
        funcs.append(lambda i=i: i)  # default arg captures current value
    return funcs


if __name__ == "__main__":
    # This will demonstrate the issue with mutable default arguments
    print(add_item("oranges"))  # Output: ['apples', 'bananas', 'oranges']
    l = add_item_fixed("pears")
    print(l)  # Output: ['pears']
    print(add_item_fixed("pears 2", l))  # Output: ['pears', 'pears 2']

    print([f() for f in bad_lambdas()])   # Output: [2, 2, 2]  <-- surprising
    print([f() for f in good_lambdas()])  # Output: [0, 1, 2]


