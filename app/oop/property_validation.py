class Email:
    def __init__(self):
        self._email = None

    @property
    def email(self):
        return self.email

    @email.setter
    def email(self, value):

        self.validate_email(value)
        self._email = value

    def validate_email(self, value: str):

        if not value:
            raise ValueError("Email cannot be empty")
        elif value.strip() == "":
            raise ValueError("Email cannot be empty")
        elif "@" not in value:
            raise ValueError("Invalid email address")
        elif "." not in value:
            raise ValueError("Invalid email address")

        pass
