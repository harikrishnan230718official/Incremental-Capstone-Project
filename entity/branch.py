class Branch:

    def __init__(self, branch_id=None, branch_name="",
                 city=""):

        self._branch_id = branch_id
        self._branch_name = branch_name
        self._city = city

    # Branch ID
    @property
    def branch_id(self):
        return self._branch_id

    @branch_id.setter
    def branch_id(self, value):
        self._branch_id = value

    # Branch Name
    @property
    def branch_name(self):
        return self._branch_name

    @branch_name.setter
    def branch_name(self, value):
        self._branch_name = value

    # City
    @property
    def city(self):
        return self._city

    @city.setter
    def city(self, value):
        self._city = value

    # Display Branch Details
    def __repr__(self):

        return (
            f"Branch ID: {self._branch_id}, "
            f"Branch Name: {self._branch_name}, "
            f"City: {self._city}"
        )