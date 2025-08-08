from pptx import Presentation

def get_user_input():
    # Get presentation title
    print("Let's create a PowerPoint presentation!")
    presentation_title = input("Enter the title of your presentation: ")
    
    # Collect slide information
    slides = {}
    while True:
        slide_title = input("\nEnter the title for a slide (or type 'done' to finish): ")
        if slide_title.lower() == 'done':
            break
        slide_content = input("Enter the content for this slide (use '\\n' for new lines or bullet points): ")
        slides[slide_title] = slide_content
    
    return presentation_title, slides

def create_ppt(title, slides_content):
    # Create a presentation object
    prs = Presentation()
    
    # Title Slide
    title_slide_layout = prs.slide_layouts[0]  # 0 is the layout for title slide
    slide = prs.slides.add_slide(title_slide_layout)
    title_placeholder = slide.shapes.title
    subtitle_placeholder = slide.placeholders[1]
    title_placeholder.text = title
    subtitle_placeholder.text = "Created using Python and the 'python-pptx' library."
    
    # Adding content slides
    bullet_slide_layout = prs.slide_layouts[1]  # 1 is the layout for title and content
    for slide_title, content in slides_content.items():
        slide = prs.slides.add_slide(bullet_slide_layout)
        title_placeholder = slide.shapes.title
        body_placeholder = slide.placeholders[1]
        title_placeholder.text = slide_title
        tf = body_placeholder.text_frame
        tf.text = content
    
    # Save the presentation
    filename = "user_generated_presentation1.pptx"
    prs.save(filename)
    print(f"\nPowerPoint presentation saved as '{filename}'!")

def main():
    # Get user instructions
    presentation_title, slides = get_user_input()
    
    # Check if any slides were added
    if not slides:
        print("No slides were added. Creating a presentation with only a title slide.")
    
    # Generate the PPT
    create_ppt(presentation_title, slides)

if __name__ == "__main__":
    main()