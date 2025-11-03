from src.models.enum.actFileType import ActFileTypes

from src.extractors.baseActExtractor import BaseActExtractor
from src.extractors.ONECActExtractor import ONECActExtractor
from src.extractors.preparedActExtractor import PreparedActExtractor


class ActExtractorFactory:
    def create_extractor(self, file_type: ActFileTypes) -> BaseActExtractor:
        if file_type == ActFileTypes.ONEC:
            return ONECActExtractor()
        elif file_type == ActFileTypes.PREPARED:
            return PreparedActExtractor()
        else:
            raise ValueError(f"Incorrect file type: {file_type}")
