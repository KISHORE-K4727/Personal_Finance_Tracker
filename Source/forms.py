
"""from flask_wtf import FlaskForm
from wtforms import (
    DecimalField,
    SelectField,
    StringField,
    DateField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    NumberRange,
    Optional,
    Length
)


class TransactionForm(FlaskForm):

    # Transaction amount
    amount = DecimalField(
        "Amount",
        validators=[
            DataRequired(message="Amount is required."),
            NumberRange(
                min=0.01,
                message="Amount must be greater than zero."
            )
        ],
        places=2
    )

    # Category selection
    category_id = SelectField(
        "Category",
        coerce=int,
        validators=[
            DataRequired(message="Please select a category.")
        ]
    )

    # Income or Expense
    transaction_type = SelectField(
        "Transaction Type",
        choices=[
            ("Income", "Income"),
            ("Expense", "Expense")
        ],
        validators=[DataRequired()]
    )

    # Optional description
    description = StringField(
        "Description",
        validators=[
            Optional(),
            Length(max=255)
        ]
    )

    # Transaction date
    date = DateField(
        "Date",
        format="%Y-%m-%d",
        validators=[
            DataRequired(message="Date is required.")
        ]
    )

    # Submit button
    submit = SubmitField("Save Transaction")"""


from flask_wtf import FlaskForm
from wtforms.validators import ValidationError
from datetime import date

def not_future_date(form, field):

    if field.data and field.data > date.today():
        raise ValidationError(
            "Transaction date cannot be in the future."
        )
from wtforms import (
    DecimalField,
    SelectField,
    StringField,
    DateField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    NumberRange,
    Optional,
    Length
)


class TransactionForm(FlaskForm):

    # Amount
    amount = DecimalField(
        "Amount",
        validators=[
            DataRequired(message="Amount is required."),
            NumberRange(
                min=0.01,
                message="Amount must be greater than zero."
            )
        ],
        places=2
    )

    # Category
    category_id = SelectField(
        "Category",
        coerce=int,
        choices=[(0, "Select Category")],
        validators=[
            DataRequired(message="Please select a category.")
        ]
    )

    # Transaction type
    transaction_type = SelectField(
        "Transaction Type",
        choices=[
            ("Income", "Income"),
            ("Expense", "Expense")
        ],
        validators=[
            DataRequired(message="Please select transaction type.")
        ]
    )

    # Description
    description = StringField(
        "Description",
        validators=[
            Optional(),
            Length(max=255)
        ]
    )

    # Date
    date = DateField(
        "Date",
        format="%Y-%m-%d",
        validators=[
            DataRequired(message="Date is required."),
            not_future_date
        ]
    )

    # Submit
    submit = SubmitField("Save Transaction")
