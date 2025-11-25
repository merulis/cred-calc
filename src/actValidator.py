import pandas as pd

from src.models.enum.actFileType import ActFileTypes


class ActValidator:
    def validate(self, act_df: pd.DataFrame) -> ActFileTypes:
        if act_df.iat[0, 1] == "Акт сверки":
            return ActFileTypes.ONEC
        elif len(act_df.loc[0].to_list()) == 4:
            return ActFileTypes.PREPARED
        else:
            raise ValueError("Undefined act format")
