class StudentInventory:

    def __init__(self):
        self.filename = "StudentDataClass.txt"

    def Switch(self):
        try:
            a = int(input(
                "Choose a number:\n"
                "1. View Existing Student Data\n"
                "2. Create New Student Data\n"
                "3. Modify Existing Student Data\n"
                "4. Delete Existing Student Data\n"
                "5. Exit Program\n"
            ))

            match a:
                case 1:
                    print("View Existing Student Data")
                    self.ViewSD()

                case 2:
                    print("Create New Student Data")
                    self.CreateSD()

                case 3:
                    print("Modify Existing Student Data")
                    self.ModifySD()

                case 4:
                    print("Delete Existing Student Data")
                    self.DeleteSD()

                case 5:
                    print("Exit Program")
                    quit()

                case _:
                    print("Enter a valid choice")
                    self.Switch()

        except ValueError:
            print("**** KINDLY ENTER A VALID NUMBER ****")
            self.Switch()

    def ViewSD(self):
        try:
            with open(self.filename, "r") as file:
                if file.readline().startswith("ID,Name,Age,Gender,Group"):
                    print("CURRENT LIST OF OLD STUDENTS\n")
                    print(file.read())
        except FileNotFoundError:
            print("NO DATA FOUND. CREATE NEW STUDENT LIST")

        a = input("Press any Key for Main Menu\nPress X for EXIT\n")
        if a.upper() == "X":
            quit()
        self.Switch()

    def CreateSD(self):

        # Ensure header exists
        try:
            with open(self.filename, "r") as file:
                if not file.readline().startswith("ID,Name,Age,Gender,Group"):
                    raise FileNotFoundError
        except:
            print("CREATING NEW STUDENT LIST\n")
            with open(self.filename, "w") as file:
                header = "ID,Name,Age,Gender,Group"
                for i in range(1, 6):
                    header += f",Subj{i},Mark{i}"
                file.write(header + "\n")

        ID = input("Enter Student ID Number: ")
        Name = input("Enter Student Name: ")
        Age = int(input("Enter Age: "))
        Gender = input("Enter Gender (M/F/O): ")
        Group = input("Enter Group Name (CSC, IT, MECH, ECE, EEE): ")

        NoOfSubj = int(input("Enter Number of Subjects: "))
        SubMark = ""

        for i in range(NoOfSubj):
            Subj = input("Enter Subject Name: ")
            SubjMarks = input("Enter Subject Marks: ")
            SubMark += f",{Subj},{SubjMarks}"

        with open(self.filename, "a") as file:
            file.write(f"{ID},{Name},{Age},{Gender},{Group},{NoOfSubj}{SubMark}\n")

        self.Switch()

    def ModifySD(self):
        print("Enter Student ID to modify")
        self.DeleteSD()
        print("Enter new data for student")
        self.CreateSD()

    def DeleteSD(self):
        Match = input("Enter the Student ID Number\n")

        with open(self.filename, "r") as file:
            lines = file.readlines()

        with open(self.filename, "w") as file:
            for line in lines:
                if not line.startswith(Match + ","):
                    file.write(line)

        self.Switch()


# Create object and start program
system = StudentInventory()
system.Switch()