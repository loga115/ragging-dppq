import unittest
from unittest.mock import patch, mock_open, MagicMock
import sys
import os

class TestIdentifyDisease(unittest.TestCase):
    @patch('builtins.input', side_effect=['coffee', 'small, pale yellow spots on the upper surface of the leaves'])
    @patch('os.listdir', return_value=[
        'coffee_IX_Description_of_diseases.txt',
        'coffee_IV_Crop_Stage-wise_IPM.txt'
    ])
    @patch('builtins.open', new_callable=mock_open)
    @patch('google.generativeai.GenerativeModel')
    @patch('os.getenv', return_value='fake-key')
    def test_identify_disease_flow(self, mock_getenv, mock_model, mock_open_fn, mock_listdir, mock_input):
        # Mock file reads
        disease_context = 'Coffee leaf rust: small, pale yellow spots on the upper surface of the leaves.'
        ipm_context = 'Recommended treatment: Use resistant varieties.'
        mock_open_fn.side_effect = [
            mock_open(read_data=disease_context).return_value,
            mock_open(read_data=ipm_context).return_value
        ]
        # Mock Gemini response
        mock_instance = MagicMock()
        mock_instance.generate_content.side_effect = [
            MagicMock(text='Coffee leaf rust\nReason: Symptoms match.'),
            MagicMock(text='Use resistant varieties. Reason: Most effective.')
        ]
        mock_model.return_value = mock_instance
        # Patch sys.stdout to capture prints
        with patch('sys.stdout') as mock_stdout:
            import identify_disease
            # Check output
            output = ''.join([str(call.args[0]) for call in mock_stdout.write.call_args_list])
            self.assertIn('Gemini Response:', output)
            self.assertIn('Coffee leaf rust', output)
            self.assertIn('Gemini Treatment Recommendation:', output)
            self.assertIn('Use resistant varieties', output)

if __name__ == '__main__':
    unittest.main()
