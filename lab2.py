
# Laboratory Work 2

logins = ["student1", "student2", "student3", "student4"]
passwords = ["1111", "2222", "3333", "4444"]

grades = [
    [10, 8, 12, 5, 3],
    [7, 9, 4, 11, 6],
    [12, 10, 8, 2, 5],
    [3, 4, 6, 9, 11]
]

login = input("Enter your login: ")
password = input("Enter your password: ")

if login in logins:
    index = logins.index(login)

    if password == passwords[index]:
        print("\nLogin successful!")
        print("Your grades:", grades[index])

        satisfactory = 0
        unsatisfactory = 0

        for grade in grades[index]:
            if 5 <= grade <= 12:
                satisfactory += 1
            elif 1 <= grade <= 4:
                unsatisfactory += 1

        print("Satisfactory grades (5-12):", satisfactory)
        print("Unsatisfactory grades (1-4):", unsatisfactory)

    else:
        print("Incorrect password!")
else:
    print("User not found!")
