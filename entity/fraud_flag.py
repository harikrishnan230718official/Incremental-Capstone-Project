from datetime import datetime


class FraudFlag:

    def __init__(self, flag_id=None, transaction_id=None,
                 reason="", flagged_on=None, reviewed=False):

        self._flag_id = flag_id
        self._transaction_id = transaction_id
        self._reason = reason
        self._flagged_on = flagged_on or datetime.now()
        self._reviewed = bool(reviewed)

    # Flag ID
    @property
    def flag_id(self):
        return self._flag_id

    @flag_id.setter
    def flag_id(self, value):
        self._flag_id = value

    # Transaction ID
    @property
    def transaction_id(self):
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value):
        self._transaction_id = value

    # Reason
    @property
    def reason(self):
        return self._reason

    @reason.setter
    def reason(self, value):
        self._reason = value

    # Flagged On
    @property
    def flagged_on(self):
        return self._flagged_on

    @flagged_on.setter
    def flagged_on(self, value):
        self._flagged_on = value

    # Reviewed
    @property
    def reviewed(self):
        return self._reviewed

    @reviewed.setter
    def reviewed(self, value):
        self._reviewed = bool(value)

    # Mark Fraud Flag as Reviewed
    def mark_reviewed(self):

        if self._reviewed:

            raise ValueError(
                f"Fraud flag {self._flag_id} has already been reviewed"
            )

        self._reviewed = True

    # Display Fraud Flag Details
    def __repr__(self):

        return (
            f"Flag ID: {self._flag_id}, "
            f"Transaction ID: {self._transaction_id}, "
            f"Reason: {self._reason}, "
            f"Flagged On: {self._flagged_on}, "
            f"Reviewed: {self._reviewed}"
        )