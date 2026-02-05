import os
import glob
from PIL import Image
import img2pdf

def crop_images_and_create_pdf(input_folder, output_pdf_path, inches_to_crop_bottom):
    """
    Crops the specified number of inches from the bottom of all JPG images 
    in a folder and combines them into a single PDF.
    """
    DPI = 96 # Standard assumption: 96 pixels per inch
    pixels_to_crop = inches_to_crop_bottom * DPI
    temp_folder = "temp_cropped"
    if not os.path.exists(temp_folder):
        os.makedirs(temp_folder)

    image_files = glob.glob(os.path.join(input_folder, "*.jpg")) + glob.glob(os.path.join(input_folder, "*.jpeg"))
    image_files.sort() 

    if not image_files:
        print(f"No JPG/JPEG images found in {input_folder}")
        return

    processed_images = []

    for image_file in image_files:
        try:
            with Image.open(image_file) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                width, height = img.size
                
                # Calculate the crop area: crop from the current bottom up by 'pixels_to_crop'
                # Coordinates: (left, top, right, bottom)
                # left=0, top=0, right=full width, bottom=full height - pixels_to_crop
                crop_area = (0, 0, width, height - pixels_to_crop)
                
                # Ensure the crop area is valid (e.g. not cropping the entire image)
                if crop_area[3] <= crop_area[1]:
                    print(f"Error: Crop area invalid for {os.path.basename(image_file)}. Image too short?")
                    continue

                cropped_img = img.crop(crop_area)
                
                temp_path = os.path.join(temp_folder, f"cropped_{os.path.basename(image_file)}")
                cropped_img.save(temp_path, 'JPEG')
                processed_images.append(temp_path)
                print(f"Cropped {inches_to_crop_bottom} inches from the bottom of {os.path.basename(image_file)}")

        except IOError as e:
            print(f"Error processing image {image_file}: {e}")

    if processed_images:
        try:
            with open(output_pdf_path, "wb") as f:
                f.write(img2pdf.convert(processed_images))
            print(f"\nSuccessfully created PDF: {output_pdf_path}")
        except img2pdf.ImageOpenError as e:
            print(f"Error converting images to PDF: {e}")
        
    for temp_file in processed_images:
        os.remove(temp_file)
    os.rmdir(temp_folder)
    print("Cleaned up temporary files.")

# --- Example Usage ---

# Define the input folder path
input_folder_path = "G:\\My Drive\\neomakdocs\\Personal Documents\\Athreyam\\Ayyappan Stotram"

# Define the output PDF file name
output_pdf_filename = "G:\\My Drive\\neomakdocs\\Personal Documents\\Athreyam\\Ayyappan Stotram\\output_cropped_images.pdf"

# Specify the amount to crop from the bottom in inches
inches_to_crop = 1.0 

# Run the function
crop_images_and_create_pdf(input_folder_path, output_pdf_filename, inches_to_crop)
